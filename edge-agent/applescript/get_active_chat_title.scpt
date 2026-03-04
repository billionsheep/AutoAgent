tell application "System Events"
    tell process "WeChat"
        if (count of windows) is 0 then
            return ""
        end if
        return name of front window
    end tell
end tell
