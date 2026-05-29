"""Pick a transport mode (plain requests / Wayback / FlareSolverr)."""
import pywod
from pywod import Transport


def main() -> None:
    # plain requests, no TLS impersonation
    t = Transport(mode="requests")
    w = pywod.word_of_the_day("en", transport=t)
    print("requests:", w.word)

    # the same call against the Internet Archive snapshot
    archive = Transport(mode="wayback")
    try:
        w = pywod.word_of_the_day("en", transport=archive)
        print("wayback:", w.word)
    except Exception as exc:
        print("wayback unavailable:", exc)


if __name__ == "__main__":
    main()
