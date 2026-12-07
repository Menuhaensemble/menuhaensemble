"""Find the main performer in a frame (YuNet face detector). Returns (cx, cy, face_h) in source pixels or None."""
import os, cv2
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models', 'yunet.onnx')
def find(path, crop=None):
    im = cv2.imread(path)
    if crop: x0, y0, x1, y1 = crop; im = im[y0:y1, x0:x1]
    else: x0 = y0 = 0
    h, w = im.shape[:2]
    det = cv2.FaceDetectorYN.create(M, '', (w, h), 0.6, 0.3, 50)
    _, faces = det.detect(im)
    if faces is None: return None
    f = max(faces, key=lambda f: f[2] * f[3] * f[14])  # biggest confident face = main performer
    return (x0 + f[0] + f[2] / 2, y0 + f[1] + f[3] / 2, f[3], len(faces))
