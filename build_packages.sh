#!/bin/bash

# Build Debian package
echo "Building Debian package..."

# Copy files to debian package directory
cp pet.py debian-package/usr/local/share/desktoppet/
cp pet.gif debian-package/usr/local/share/desktoppet/
cp pet_walk.gif debian-package/usr/local/share/desktoppet/
cp icon.gif debian-package/usr/local/share/desktoppet/
cp DesktopPet.sh debian-package/usr/local/share/desktoppet/
cp DesktopPet.desktop debian-package/usr/share/applications/

# Set permissions
chmod 755 debian-package/DEBIAN/postinst
chmod -R 755 debian-package/usr/local/share/desktoppet
chmod 644 debian-package/usr/share/applications/DesktopPet.desktop

# Build the .deb package
dpkg-deb --build debian-package desktoppet_1.0.0_all.deb

echo "Debian package built as desktoppet_1.0.0_all.deb"

# Build AppImage
echo "Building AppImage..."

# Copy files to AppDir
mkdir -p AppDir/usr/share/desktoppet
mkdir -p AppDir/usr/bin
cp pet.py AppDir/usr/share/desktoppet/
cp pet.gif AppDir/usr/share/desktoppet/
cp pet_walk.gif AppDir/usr/share/desktoppet/
cp icon.gif AppDir/usr/share/desktoppet/
chmod +x AppDir/AppRun

# Download appimagetool if not present
if [ ! -f appimagetool-x86_64.AppImage ]; then
    wget https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage
    chmod +x appimagetool-x86_64.AppImage
fi

# Build the AppImage
./appimagetool-x86_64.AppImage AppDir DesktopPet-x86_64.AppImage

echo "AppImage built as DesktopPet-x86_64.AppImage"
