# AXIOM second-version cover (made in code, Dec 28, 2026)

The whole room leans: columns, floor, light and every iron plumb bob. One gold bob, carrying the mark, hangs true.
Made in Blender (bpy 5.3.1, no paid generation) and set in the locked Dreamforge plaque with the black velvet. Output: `assets/covers/023_AXIOM_SECOND_VERSION_vertical.png`.

From the hub root:

    pip install bpy cairocffi fonttools opencv-python-headless
    python3 art/axiom/second-version/cover/scene.py "$PWD/art.png" .67 80      # about 11 min on 2 CPU cores
    python3 art/axiom/second-version/cover/comp.py art.png cover.png
    python3 scripts/cover_geometry.py cover.png

`comp.py` takes the frame, header and velvet from the 034 cover and draws the title. Install the hub's Cormorant Garamond first. Change the title and number there to reuse it.
