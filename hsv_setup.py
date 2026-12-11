#!/usr/bin/env python3
import argparse
import cv2
import numpy as np

# OpenCV: H=0..179, S/V=0..255. Начальные значения, не калибровка.
DEFAULTS = {
    'orange': [(0, 100, 100, 22, 255, 255)],
    'burgundy': [(0, 65, 30, 12, 255, 145), (165, 65, 30, 179, 255, 145)],
    'blue': [(100, 80, 45, 135, 255, 255)],
    'pink': [(145, 55, 100, 179, 255, 255)],
    'cyan': [(80, 75, 65, 99, 255, 255)],
}


def mask_for(hsv, ranges):
    mask = np.zeros(hsv.shape[:2], np.uint8)
    for h1, s1, v1, h2, s2, v2 in ranges:
        if h1 <= h2:
            part = cv2.inRange(hsv, (h1,s1,v1), (h2,s2,v2))
        else:  # диапазон через границу красного 179 -> 0
            part = cv2.inRange(hsv,(h1,s1,v1),(179,s2,v2)) | cv2.inRange(hsv,(0,s1,v1),(h2,s2,v2))
        mask |= part
    kernel = np.ones((3,3), np.uint8)
    return cv2.morphologyEx(cv2.morphologyEx(mask, cv2.MORPH_OPEN,kernel),cv2.MORPH_CLOSE,kernel)


class Source:
    def __init__(self, image=None, webcam=None):
        self.cap = self.drone = self.photo = None
        if image:
            self.photo = cv2.imread(image)
            if self.photo is None: raise RuntimeError('Cannot read image')
        elif webcam is not None:
            self.cap = cv2.VideoCapture(webcam)
            if not self.cap.isOpened(): raise RuntimeError('Cannot open webcam')
        else:
            from clover2 import Clover2
            self.drone = Clover2()
    def read(self):
        if self.photo is not None: return self.photo.copy()
        if self.cap is not None:
            ok, frame = self.cap.read()
            if not ok: raise RuntimeError('No webcam frame')
            return frame
        frame = self.drone.camera().get_image()
        if frame is None: raise RuntimeError('No drone camera frame')
        return frame
    def close(self):
        if self.cap is not None: self.cap.release()
        cv2.destroyAllWindows()


def source_args(parser):
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--image')
    group.add_argument('--webcam', type=int)


def main():
    p = argparse.ArgumentParser(); source_args(p); args = p.parse_args()
    src = Source(args.image,args.webcam)
    colors = list(DEFAULTS); saved = {k:list(v) for k,v in DEFAULTS.items()}
    names = ['H min','S min','V min','H max','S max','V max']
    win = 'HSV'; cv2.namedWindow(win,cv2.WINDOW_NORMAL)
    for name,m in zip(names,[179,255,255,179,255,255]):
        cv2.createTrackbar(name,win,0,m,lambda _:None)
    index = slot = 0
    def load():
        vals=saved[colors[index]][slot]
        for n,v in zip(names,vals): cv2.setTrackbarPos(n,win,v)
    def store():
        saved[colors[index]][slot]=tuple(cv2.getTrackbarPos(n,win) for n in names)
    load()
    print('1..5: color; A: add interval; D: remove interval; N: next interval; S: print HSV; Q: quit')
    try:
        while True:
            frame=src.read(); hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV); store()
            mask=mask_for(hsv,saved[colors[index]])
            view=frame.copy(); cv2.putText(view,f'{colors[index]} interval {slot+1}/{len(saved[colors[index]])}',(10,25),0,.65,(255,255,255),2)
            cv2.imshow('Camera',view); cv2.imshow(win,mask); cv2.imshow('Result',cv2.bitwise_and(frame,frame,mask=mask))
            key=cv2.waitKey(30)&255
            if ord('1')<=key<=ord('5'):
                index=key-ord('1'); slot=0; load()
            elif key==ord('a'):
                saved[colors[index]].append(saved[colors[index]][slot]); slot=len(saved[colors[index]])-1; load()
            elif key==ord('d') and len(saved[colors[index]])>1:
                saved[colors[index]].pop(slot); slot=0; load()
            elif key==ord('n'):
                slot=(slot+1)%len(saved[colors[index]]); load()
            elif key in (ord('s'),ord('q'),27):
                print('HSV = '+repr(saved),flush=True)
                if key!=ord('s'): break
    finally: src.close()

if __name__=='__main__': main()

