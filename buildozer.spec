[app]

title = Flappy Bird
package.name = flappybird
package.domain = org.example
source.dir = .
source.include_exts = py,txt
version = 1.0

requirements = python3,pygame-ce
p4a.bootstrap = sdl2
android.arch = arm64-v8a
orientation = portrait
fullscreen = 1

android.permissions = VIBRATE

[buildozer]

log_level = 2
warn_on_root = 1
