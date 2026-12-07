from pythonforandroid.recipe import PythonRecipe

class PygameCERecipe(PythonRecipe):
    version = "2.5.2"
    url = "https://github.com/pygame-community/pygame-ce/archive/refs/tags/2.5.2.tar.gz"
    name = "pygame-ce"

    depends = ["python3", "sdl2", "sdl2_image", "sdl2_mixer", "sdl2_ttf"]

    call_hostpython_via_targetpython = False

recipe = PygameCERecipe()
