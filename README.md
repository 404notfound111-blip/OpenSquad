# OpenSquad

- An experimental [Squad Busters](https://squadbusters.supercell.com/) server (v1.1516.1) written in Python.

![Screenshot](image-2.png)
![Screenshot](image.png)
![Screenshot](image-3.png)
## What's working?
- Home
- Account Creation
- Setting Player Name
- you can play battles
- progression will be saved
- shop

## Setup Process
To use this server, you need a pre-patched client which you can get [here](https://mega.nz/file/vscRxA6R#b4-RQ90YB9SqjCDKr_JkgawVDZ8TF6E2F0DCp3aVaFo). The client is set to connect locally by default, but the script's (`libhaccycat.so`) not compiled - so you're free to host servers.

............................
How to run on Pc:

How to run on an android phone incase you dont have a pc:
1.Download and install the pre-patched client on your android device 
2.Download Termux from [here](https://f-droid.org/packages/com.termux/) than go to settings>apps>Termux>Battery and choose unrestricted because android kills some things that are running in the background
3.Run this commands to install Python and Git:pkg install python 
pkg install git
pip install setuptools
4.Download the fork with this command: git clone https://github.com/404notfound111-blip/OpenSquad
5.when it finished downloading switch in the folder with the command: cd OpenSquad
6.run python cryptoInstaller.py to install the Cryptography library
7.run python Main.py to start the server
if you do this version,you dont have to change the ip.


Install the Cryptography library by running `cryptoInstaller.py`. After that's done, you can run the server by running the `Main.py` file.

## DISCLAIMER
This Content and any of its Sub-contents are not affiliated with, endorsed, approved or specifically sponsored by Supercell, and Supercell is not responsible for it. For more information, see Supercell's Fan-Content Policy. This is a private server running separately from the official game servers. It’s just for learning and fun — not meant to mess with the original game or cause any issues for the developers.

## Contributions
This server will not be actively maintained and is not very functional at the moment, but feel free to contribute — all pull requests are welcome!

## Special Thanks ⭐
- [S.B](https://www.github.com/PeterHackz) - Original Frida Script
- [Gabriel5](https://github.com/Gabriel55ita) - Reflection, some packet dumps and help with cryptography
