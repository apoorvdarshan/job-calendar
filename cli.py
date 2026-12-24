"""job-calendar: see and add job applications and founder messages on a page that runs on your computer.

  job-calendar                 open the calendar at http://localhost:6565
  job-calendar add '<json>'    add or update an application or message (add --help lists the fields)
  job-calendar --version

Everything is kept in ~/.job-calendar, or $JOB_CALENDAR_DATA. $JOB_CALENDAR_PORT changes the port.
"""
import sys

try:
    from . import add, server
except ImportError:      # run from a checkout
    import add
    import server


def main(args=None):
    args = sys.argv[1:] if args is None else args
    command = args[0] if args else "serve"
    if command in ("-h", "--help", "help"):
        print(__doc__.strip())
    elif command in ("-V", "--version"):
        from importlib.metadata import version
        print("job-calendar", version("job-calendar"))
    elif command == "serve" and len(args) < 2:
        server.main()
    elif command == "add":
        add.main(args[1:])
    else:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
