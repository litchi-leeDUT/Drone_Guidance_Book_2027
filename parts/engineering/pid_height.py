"""教材第 2 章定高仿真。只做数值计算，不连接设备。"""


def step(e, v, I, dt, lo, hi, ki=1.0, clamp=True):
    raw = 4.0 * e + I - 4.0 * v
    a = min(hi, max(lo, raw))
    delta = ki * e * dt
    blocked = ((raw >= hi and delta > 0) or
               (raw <= lo and delta < 0))
    if not (clamp and blocked):
        I += delta
    return a, I


def simulate(*, target=1.0, height=1.0, disturbance=0.4,
             ki=1.0, dt=0.01, duration=12.0, clamp=True,
             a_min=-9.81, a_max=5.0):
    """给定恒定目标和向下扰动加速度，逐步返回时间、高度、速度、积分项与指令。"""
    if not (dt > 0 and duration >= 0 and a_min < a_max and ki >= 0):
        raise ValueError("Invalid simulation parameters")
    v = I = 0.0
    for k in range(round(duration / dt) + 1):
        a, next_I = step(target - height, v, I, dt, a_min, a_max, ki, clamp)
        yield k * dt, height, v, I, a
        v += (a - disturbance) * dt
        height += v * dt
        I = next_I


if __name__ == "__main__":
    for ki in (0.0, 1.0):
        print(f"ki={ki:.1f}   t/s   h/m     v/(m/s)  I/(m/s^2)  a/(m/s^2)")
        for k, row in enumerate(simulate(ki=ki)):
            if k % 100 == 0:
                print("       ", " ".join(f"{x:8.4f}" for x in row))

    for clamp in (False, True):
        trace = list(simulate(height=0, disturbance=0, a_max=0.5,
                              duration=8.0, clamp=clamp))
        print(f"clamp={clamp}, I(1s)={trace[100][3]:.4f}, "
              f"h_max={max(row[1] for row in trace):.4f} m")
