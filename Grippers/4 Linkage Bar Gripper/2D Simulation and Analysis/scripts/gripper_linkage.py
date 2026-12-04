"""Kinematics of one finger of the gripper (right side; the left side is its mirror image about x = 0).

Four-bar per finger:  ground O-B (frame), crank O-A (gear arm), coupler A-C (jaw), rocker B-C (link).
All lengths in mm, angles in degrees. Coordinates match the STEP assembly (x across the gripper, y along it,
z through the plates). The gear angle 'theta' is 35 deg when the jaws touch and 110 deg at full opening."""
import math
import numpy as np

O = np.array([16.5, 0.0])                    # gear axle (right)
B = np.array([20.856, -28.875])              # link pivot on the frame (right)
L_CRANK = 27.0 * 1.65                        # 44.55 mm, O -> A
THETA_CLOSED, THETA_OPEN = 35.0, 110.0
C_CLOSED = np.array([26.37151282, -68.78600042])   # link-jaw joint in the closed pose (joint C moved to the jaw centre in v5.3)
P0 = np.array([0.0, -121.836])               # pad contact point (middle of the pad face) in the closed pose

def crank_pin(theta):
    t = math.radians(theta)
    return O + L_CRANK * np.array([math.sin(t), -math.cos(t)])

A_CLOSED = crank_pin(THETA_CLOSED)
L_LINK = float(np.linalg.norm(C_CLOSED - B))       # 40.29 mm
L_JAW = float(np.linalg.norm(C_CLOSED - A_CLOSED)) # 35.90 mm
cross = lambda a, b: a[0] * b[1] - a[1] * b[0]
_SGN = np.sign(cross(A_CLOSED - B, C_CLOSED - B))

def rocker_pin(theta):
    """Joint C: intersection of circle(B, L_LINK) and circle(A, L_JAW), on the assembled branch."""
    A = crank_pin(theta); d = A - B; dist = np.linalg.norm(d)
    a = (L_LINK ** 2 - L_JAW ** 2 + dist ** 2) / (2 * dist); h = math.sqrt(max(L_LINK ** 2 - a ** 2, 0.0))
    e = d / dist; n = np.array([-e[1], e[0]])
    for s in (1, -1):
        C = B + a * e + s * h * n
        if np.sign(cross(A - B, C - B)) == _SGN:
            return C

def rot(v, a):
    return np.array([math.cos(a) * v[0] - math.sin(a) * v[1], math.sin(a) * v[0] + math.cos(a) * v[1]])

def jaw_pose(theta):
    """A, C, jaw rotation phi (rad, since closed) and a function mapping closed-pose jaw points to their position."""
    A, C = crank_pin(theta), rocker_pin(theta)
    phi = math.atan2(*(C - A)[::-1]) - math.atan2(*(C_CLOSED - A_CLOSED)[::-1])
    return A, C, phi, (lambda p: A + rot(np.asarray(p) - A_CLOSED, phi))

def statics(theta, mu_payload=0.0):
    """Forces per 1 N of grip force on the right pad.
    The object pushes the pad along its outward normal n (1 N). With mu_payload > 0 a held payload also pulls the
    pad along -y (gripper pointing down) with mu_payload N.
    Returns: TR = torque the gear body must supply (N.mm per N of grip), FA = force from the gear arm on the jaw at A,
    fC = link force (negative = tension), u = link direction B->C, P = pad point, phi = jaw rotation."""
    A, C, phi, T = jaw_pose(theta)
    P = T(P0); n = rot(np.array([1.0, 0.0]), phi)
    Fp = n + np.array([0.0, -mu_payload])
    u = (C - B) / np.linalg.norm(C - B)
    fC = -cross(P - A, Fp) / cross(C - A, u)          # moments about A on the jaw
    FA = -(Fp + fC * u)
    TR = cross(A - O, -FA)
    return dict(TR=TR, FA=FA, fC=fC, u=u, P=P, phi=phi, A=A, C=C)

def opening(theta):
    return 2 * jaw_pose(theta)[3](P0)[0]

def theta_for_opening(w):
    ths = np.arange(THETA_CLOSED, THETA_OPEN + 1e-9, 0.05)
    return float(np.interp(w, [opening(t) for t in ths], ths))
