import sys
import time
import urllib.request

def check(url, retries=10, delay=3):
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                body = resp.read().decode()
                print(f"[{attempt}/{retries}] {resp.status} {body}")
                if resp.status == 200:
                    return True
        except Exception as e:
            print(f"[{attempt}/{retries}] not ready yet: {e}")
        time.sleep(delay)
    return False

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000/health"
    if check(url):
        print("Health check PASSED")
        sys.exit(0)
    print("Health check FAILED")
    sys.exit(1)
