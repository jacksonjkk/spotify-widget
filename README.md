## made for spotify appilications on linux 
To add it to you system,

1.make it executable

chmod +x /home/xxxxx/xxxxxxx/widget.py

## 2.Create a desktop launcher

nano ~/.local/share/applications/spotify-widget.desktop

paste in this 

[Desktop Entry]
Name=Spotify Widget
Exec=/usr/bin/python3 /home/jacksonjk/Desktop/widget/widget.py
Icon=spotify
Type=Application
Comment=Floating Spotify Control Widget
Terminal=false
Categories=AudioVideo;Player;
StartupNotify=false

#save and exit 

## 3. Make the launcher executable

chmod +x ~/.local/share/applications/spotify-widget.desktop

## the widget will be available in you application lists
