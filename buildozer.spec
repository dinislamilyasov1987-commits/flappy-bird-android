[app]
p4a.local_recipes = ./p4a-recipes

title = Flappy Bird
package.name = flappybird
android.api = 35
android.minapi = 24
android.build_tools_version = 35.0.0
source.dir = .
android.archs = arm64-v8a
android.skip_update = True
android.accept_sdk_license = True
package.domain = org.example
source.dir = .
source.include_exts = py,txt
version = 1.0

requirements = python3,pygame-ce
p4a.bootstrap = sdl2
orientation = portrait
fullscreen = 1

android.permissions = VIBRATE

[buildozer]

log_level = 2
warn_on_root = 1
