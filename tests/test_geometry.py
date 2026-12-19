from math import nan
import pytest

from benchmarks.domain_coding.T01.evaluation.geometry import inspect_faces, overlap

# A single calibration solid, unrelated to the benchmark asset.
POINTS = [(0,0,0), (1,0,0), (1,1,0), (0,1,0),
          (0,0,1), (1,0,1), (1,1,1), (0,1,1)]
FACES = [[0,3,2,1], [4,5,6,7], [0,1,5,4], [3,7,6,2], [0,4,7,3], [1,2,6,5]]


def test_box() -> None:
    assert inspect_faces(POINTS, FACES).bounds == ((0,0,0), (1,1,1))
    inspect_faces(POINTS, [f[::-1] for f in FACES], -1)
    inspect_faces(POINTS, FACES[1:] + [[0,3,2], [2,1,0]])


@pytest.mark.parametrize("offset, expected", [(1, False), (0.9995, False), (0.99, True)])
def test_overlap(offset: float, expected: bool) -> None:
    moved = [(x+offset,y,z) for x,y,z in POINTS]
    assert overlap(inspect_faces(POINTS, FACES), inspect_faces(moved, FACES)) == expected


@pytest.mark.parametrize("faces", [
    FACES[:-1], FACES + [FACES[0]], FACES[1:] + [[0,1,2,3]],
    [[0,1,9]], [[0,1,1]], [[-1,2,3]],
])
def test_broken_faces(faces: list[list[int]]) -> None:
    with pytest.raises(ValueError, match="E04"):
        inspect_faces(POINTS, faces)


@pytest.mark.parametrize("point", [(nan,0,0), (0.5,0,0), (1,0,0)])
def test_bad_vertices(point: tuple[float, float, float]) -> None:
    with pytest.raises(ValueError, match="E04"):
        inspect_faces([point, *POINTS[1:]], FACES)
