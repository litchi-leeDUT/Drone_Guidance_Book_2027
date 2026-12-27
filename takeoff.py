"""高度反馈与 PWM 教学仿真。只做数值计算，不连接飞控。Python 3，无第三方依赖。"""

def pwm_example(u):
    if not 0 <= u <= 1:
        raise ValueError("expected a command in [0, 1]")
    period_us = 1_000_000 / 400
    width_us = 1000 + 1000 * u
    duty = width_us / period_us
    return width_us, duty, round(10000 * duty)


def simulate():
    m, g, dt = 0.8, 9.81, 0.01
    target, h, v = 1.0, 0.0, 0.0
    kp, kd = 4.0, 4.0
    for k in range(501):
        error = target - h
        a_cmd = kp * error - kd * v
        thrust = max(0.0, m * (g + a_cmd))
        yield k * dt, h, v, thrust
        a = thrust / m - g
        v += a * dt
        h += v * dt


if __name__ == "__main__":
    print("command    width/us    duty    high_ticks")
    for u in (0, 0.2, 0.5, 1):
        width, duty, ticks = pwm_example(u)
        print(f"{u:7.0%} {width:11.0f} {duty:7.0%} {ticks:10d}")
    print("time/s    h/m     v/(m/s)    thrust/N")
    for k, (t, height, speed, force) in enumerate(simulate()):
        if k % 50 == 0:
            print(f"{t:5.2f} {height:8.4f} {speed:9.4f} {force:11.4f}")
