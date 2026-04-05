import cv2
import numpy as np
import ArducamDepthCamera as ac
import threading
import time
import pygame
import sys

# ===== Audio feedback module with stereo panning and volume control =====
class AudioFeedback:
    def __init__(self, sample_rate=44100, bits=16, debounce_ms=100):
        self.sample_rate = sample_rate
        self.bits = bits
        pygame.mixer.pre_init(sample_rate, bits, 2)
        pygame.init()
        self.lock = threading.Lock()
        self.debounce_ms = debounce_ms
        self.last_play_time = 0

    def play_beep(self, frequency, duration=0.1, pan=0.0, volume=1.0):
        now = int(time.time() * 1000)
        if now - self.last_play_time < self.debounce_ms:
            return
        self.last_play_time = now

        num_samples = int(round(duration * self.sample_rate))
        t = np.linspace(0, duration, num_samples, endpoint=False)
        sine_wave = np.sin(2 * np.pi * frequency * t)

        base_amplitude = (2**(self.bits - 1) - 1)
        amplitude = base_amplitude * volume

        left_gain = np.clip(0.0 + pan, 0.0, 1.0)
        right_gain = np.clip(0.0 - pan, 0.0, 1.0)

        left_channel = (amplitude * sine_wave * left_gain).astype(np.int16)
        right_channel = (amplitude * sine_wave * right_gain).astype(np.int16)
        buf = np.column_stack((left_channel, right_channel))

        sound = pygame.sndarray.make_sound(buf)
        sound.play(loops=0)

# ===== Depth detection and processing module =====
class DepthDetector:
    def __init__(self):
        self.cam = ac.ArducamCamera()

    def open_camera(self):
        ret = self.cam.open(ac.TOFConnect.CSI, 0)
        if ret != 0:
            raise RuntimeError(f"Camera open failed, code {ret}")
        ret = self.cam.start(ac.TOFOutput.DEPTH)
        if ret != 0:
            raise RuntimeError(f"Camera start failed, code {ret}")
        info = self.cam.getCameraInfo()
        self.width, self.height = info.width, info.height

    def close_camera(self):
        self.cam.stop()
        self.cam.close()

    def get_depth_info(self):
        frame = self.cam.requestFrame(2000)
        if frame is None or not isinstance(frame, ac.DepthData):
            return None, None, None
        depth_map = frame.getDepthData()
        self.cam.releaseFrame(frame)

        h, w = depth_map.shape
        left_half = depth_map[:, :w//2]
        right_half = depth_map[:, w//2:]

        left_mean = np.mean(left_half)
        right_mean = np.mean(right_half)

        avg_depth = (left_mean + right_mean) / 2
        pan = np.clip((right_mean - left_mean) / (left_mean + right_mean + 1e-6), -1.0, 1.0)

        return avg_depth, pan, depth_map

# ===== Terminal input thread =====
class TerminalInputHandler(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.quit = False
        self.toggle_gui = False

    def run(self):
        while not self.quit:
            try:
                char = sys.stdin.read(1)
                if char == 'q':
                    self.quit = True
                elif char == 'c':
                    self.toggle_gui = not self.toggle_gui
            except Exception:
                pass

def main():
    detector = DepthDetector()
    audio = AudioFeedback(debounce_ms=50)
    input_handler = TerminalInputHandler()
    input_handler.start()

    show_gui = False

    try:
        detector.open_camera()
        print("Camera started, resolution {}x{}".format(detector.width, detector.height))
        print("Press 'c' to toggle GUI, 'q' to quit.")

        while not input_handler.quit:
            depth, pan, depth_map = detector.get_depth_info()
            if depth is not None:
                min_depth = 100
                max_depth = 2500

                freq = 2000 - (depth / 2)
                volume = np.clip((max_depth - depth) / (max_depth - min_depth), 0.0, 1.0)

                if min_depth <= depth <= max_depth:
                    audio.play_beep(freq, duration=0.05, pan=pan, volume=volume)

                if input_handler.toggle_gui:
                    show_gui = not show_gui
                    input_handler.toggle_gui = False  # reset flag

                if show_gui:
                    img_color = cv2.normalize(depth_map, None, 0, 255, cv2.NORM_MINMAX)
                    img_color = np.uint8(img_color)
                    img_color = cv2.cvtColor(img_color, cv2.COLOR_GRAY2BGR)
                    
                    # Resize the image
                    width = int(img_color.shape[1])
                    height = int(img_color.shape[0])
                    dim = (width, height)
                    img_resized = cv2.resize(img_color, dim, interpolation=cv2.INTER_LINEAR)
                    
                    # Show the image in a resizable window
                    cv2.namedWindow("Depth Map", cv2.WINDOW_NORMAL)
                    cv2.resizeWindow("Depth Map", width, height)
                    cv2.imshow("Depth Map", img_resized)

                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                else:
                    cv2.destroyAllWindows()

    finally:
        detector.close_camera()
        cv2.destroyAllWindows()
        print("Application terminated.")

if __name__ == '__main__':
    import tty, termios     
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        main()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)