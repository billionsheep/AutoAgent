on run argv
    if (count of argv) is 0 then
        return
    end if

    set replyText to item 1 of argv
    tell application "System Events"
        keystroke replyText
        key code 36
    end tell
end run
