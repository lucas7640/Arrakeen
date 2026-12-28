# The palace falcon, v10, from Lucas's own pen sketch. Seen from outside, sketch units, y up, 0 is the notch of the V.
# One solid V with upright wing ends, and a small round head with a short hooked beak to the right.
BODY = [(0, 0), (860, 655), (860, 285), (0, -470), (-860, 285), (-860, 655)]
HEAD = [(0, 45), (168, 173), (112, 250), (106, 300), (146, 296), (176, 256), (192, 306), (168, 350), (118, 388), (62, 412), (0, 412), (-54, 386), (-94, 338), (-116, 272), (-206, 202)]
def crest(k=.0535, foot=31.):
    """metres on the face, 92 wide and 60 high. x is turned round, because the faces are seen from outside"""
    return [[(-x * k, foot + (y + 470) * k) for x, y in p] for p in (BODY, HEAD)]
