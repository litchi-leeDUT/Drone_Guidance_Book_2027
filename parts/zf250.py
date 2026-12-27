"""ZhiFei-250 offline examples. No serial port or motion commands."""
import math

def read_height(frame):
    if len(frame) != 10 or frame[:5] != bytes.fromhex("F5 5F 55 02 04"):
        raise ValueError("header or length")
    if sum(frame[2:]) % 256 != 255:
        raise ValueError("checksum")
    return int.from_bytes(frame[5:9], "little", signed=True)

def heights(chunks):
    buf = bytearray()
    for chunk in chunks:
        buf.extend(chunk)
        while len(buf) >= 10:
            try:
                value = read_height(buf[:10])
            except ValueError:
                del buf[0]
                continue
            yield value
            del buf[:10]

def red_mask(bgr):
    import cv2 as cv
    hsv = cv.cvtColor(bgr, cv.COLOR_BGR2HSV)
    low = cv.inRange(hsv, (0, 90, 70), (10, 255, 255))
    high = cv.inRange(hsv, (170, 90, 70), (179, 255, 255))
    return cv.bitwise_or(low, high)

def line_error(mask):
    import cv2 as cv
    h, w = mask.shape
    points = []
    for y in (h // 4, 3 * h // 4):
        m = cv.moments(mask[y:y+1], binaryImage=True)
        if m["m00"] == 0:
            return None
        points.append((m["m10"] / m["m00"], y))
    (xf, yf), (xn, yn) = points
    return xn - w / 2, math.degrees(math.atan2(xf - xn, yn - yf))

def replay(samples, kp, ki, limit):
    last = None
    acc = 0.0
    for t, target, height in samples:
        error = target - height
        dt = 0 if last is None else t - last
        if last is not None and dt <= 0:
            raise ValueError("non-increasing time")
        acc = max(-limit, min(limit, acc + ki * error * dt))
        yield t, error, kp * error + acc
        last = t

if __name__ == "__main__":
    frame = bytes.fromhex("F5 5F 55 02 04 78 00 00 00 2C")
    bad = frame[:-1] + b"\x00"
    chunks = [b"xx" + frame[:6], frame[6:] + bad + frame]
    assert list(heights(chunks)) == [120, 120]
    assert read_height(bytes.fromhex("F5 5F 55 02 04 FF FF FF FF A8")) == -1
    print("height (cm):", list(heights(chunks)))
    samples = [(0, 60, 50), (0.1, 60, 54), (0.3, 60, 58)]
    print("time, error, PI:", list(replay(samples, 0.5, 1, 5)))
    import numpy as np
    image = np.zeros((360, 480, 3), np.uint8)
    for y in range(360):
        x = round(300 - (y - 90) / 3)
        image[y, x-4:x+5, 2] = 255
    dx, angle = line_error(red_mask(image))
    assert dx == 0 and abs(angle - 18.435) < 0.001
    assert line_error(red_mask(image * 0)) is None
    print("line (px, deg):", dx, round(angle, 2))
