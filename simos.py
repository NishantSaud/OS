"""Entry point for the SimOS application."""

import sys

from simos.gui import SimOS, tk_import_error


def main():
    if SimOS is None:
        print("Error: Tkinter is not available or failed to initialize.")
        print(f"Details: {tk_import_error}")
        print("This can happen on macOS when Python is using an incompatible Tcl/Tk build.")
        print("Use a supported Python installer such as python.org or Homebrew Python.")
        sys.exit(1)

    try:
        app = SimOS()
        app.mainloop()
    except Exception as e:
        print("Error: Tkinter GUI initialization failed.")
        print(f"Details: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
