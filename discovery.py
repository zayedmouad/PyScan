#!/usr/bin/python3
import ipaddress
import platform
import subprocess


def build_ping_command(ip: str, os_name: str):
  if os_name == "windows":
    return ["ping", "-n", "1", "-w", "2000", ip]
  if os_name == "darwin":
    return ["ping", "-c", "1", "-W", "2000", ip]
  return ["ping", "-c", "1", "-W", "2", ip]


def is_host_alive(ip: str, wait_timeout: float = 3.0):
  os_name = platform.system().lower()
  cmd = build_ping_command(ip, os_name)

  proc = subprocess.Popen(
      cmd,
      stdout=subprocess.PIPE,
      stderr=subprocess.PIPE,
      text=True,
  )

  try:
    out, err = proc.communicate(timeout=wait_timeout)
    combined = (out + "\n" + err).lower()

    if proc.returncode == 0:
      return "host is alive"
    if "unreachable" in combined or "no route" in combined:
      return "host is unreachable"
    return "host is unreachable (no reply or ICMP blocked)"
  except subprocess.TimeoutExpired:
    proc.terminate()
    try:
      proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
      proc.kill()
      proc.wait()
    return "host is unreachable (timed out)"


def subnet_pingsweep(subnet: str):
  hosts = list(ipaddress.ip_network(subnet, strict=False).hosts())
  print(f"Scanning {len(hosts)} hosts in {subnet} ...")
  for i in range(len(hosts)):
    message = is_host_alive(str(hosts[i]))
    print(f"{hosts[i]} -> {message}")


def main():
  target = input(
      "Enter the target IP address or subnet (e.g., 192.168.1.1 or"
      " 192.168.1.0/24): "
  ).strip()
  try:
    if "/" in target:
      subnet_pingsweep(target)
    else:
      ipaddress.ip_address(target)
      message = is_host_alive(target)
      print(f"{target} -> {message}")
  except ValueError:
    print(
        "Invalid input. Please enter a valid IPv4/IPv6 address or CIDR subnet."
    )


if __name__ == "__main__":
  main()
