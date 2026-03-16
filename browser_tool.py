import webbrowser


def open_amazon():
    """
    Opens the Amazon homepage in the user's default browser.
    """
    print("\n[SYSTEM] Triggering Browser Automation: Opening Amazon Login...")
    url = "https://www.amazon.in"
    webbrowser.open(url)

    return "Amazon website khol diya hai. Ab aap shopping start kar sakte hain."