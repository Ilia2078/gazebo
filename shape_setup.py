import cv2
import numpy as np
from hsv_setup import mask_for


def score(c, ref):
    return cv2.matchShapes(c, ref, cv2.CONTOURS_MATCH_I1, 0)


def main():
    from clover2 import Clover2
    from mission import HSV
    color = input('Color: ')
    cam = Clover2().camera()
    ref = None
    cv2.namedWindow('Shape')
    cv2.createTrackbar('Threshold x1000', 'Shape', 150, 1000, lambda x: None)
    while True:
        img = cam.get_image()
        if img is None:
            continue
        mask = mask_for(cv2.cvtColor(img, cv2.COLOR_BGR2HSV), HSV[color])
        cs = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
        cs = [c for c in cs if cv2.contourArea(c) > 100]
        limit = cv2.getTrackbarPos('Threshold x1000', 'Shape') / 1000
        for c in cs:
            ok = ref is not None and score(c, ref) < limit
            cv2.drawContours(img, [c], -1, (0, 255, 0) if ok else (0, 0, 255), 2)
        cv2.imshow('Shape', img)
        key = cv2.waitKey(30)
        if key == ord('t') and cs:
            c = max(cs, key=cv2.contourArea)
            ref = cv2.approxPolyDP(c, 0.008 * cv2.arcLength(c, True), True)
        if key == ord('q'):
            if ref is not None:
                print('SHAPE =', ref.reshape(-1, 2).tolist())
                print('THRESHOLD =', limit)
            break
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()

