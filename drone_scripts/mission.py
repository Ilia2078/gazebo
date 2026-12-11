import cv2
import numpy as np
import time
import json
import shutil
from pathlib import Path
from hsv_setup import mask_for
from shape_setup import score

# Вставить свои настройки сюда
HSV = {
    'orange': [0, 100, 145, 22, 255, 255],
    'burgundy': [165, 65, 30, 12, 255, 144],
    'blue': [100, 80, 45, 135, 255, 255],
    'pink': [145, 55, 145, 179, 255, 255],
    'cyan': [80, 75, 65, 99, 255, 255]
}
SHAPE = []  # вставить шаблон из shape_setup.py
THRESHOLD = 0.15
RGB = dict(orange=(255,85,0), burgundy=(128,0,32), blue=(0,0,255),
           pink=(255,50,140), cyan=(0,200,255))
X, Y = 4.38, 3.0  # шаги 1.46 и 1.0, маркер 0.25 м
H = 1.5  # высота поиска; проверить препятствия и разрешённую высоту
STEP = 0.5
CONFIRMED = False  # True только после проверки карты, камеры и полигона


def flight_time(start):
    return round(time.monotonic() - start, 2)


def detect(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    ref = np.array(SHAPE, np.int32)
    result = []
    for color in HSV:
        mask = mask_for(hsv, HSV[color])
        cs = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
        for c in cs:
            x, y, w, h = cv2.boundingRect(c)
            if min(x, y, img.shape[1]-x-w, img.shape[0]-y-h) < 3:
                continue
            if cv2.contourArea(c) < 100 or score(c, ref) > THRESHOLD:
                continue
            m = cv2.moments(c)
            uv = (m['m10']/m['m00'], m['m01']/m['m00'])
            result.append((color, c, uv))
    return result


def inside(p):
    return 0 <= p[0] <= X and 0 <= p[1] <= Y


def plane(o, d, z):
    return o + (z-o[2])/d[2]*d


def main():
    from clover2 import Clover2
    import rclpy
    from rclpy.time import Time
    from tf2_ros import Buffer, TransformListener
    from cv_bridge import CvBridge
    from scipy.spatial.transform import Rotation

    if not CONFIRMED or len(SHAPE) < 5:
        raise ValueError('Check arena and paste SHAPE first')
    drone = Clover2()
    cam, led = drone.camera(), drone.led()
    node = rclpy.create_node('object_monitor')
    tf = Buffer()
    listener = TransformListener(tf, node, spin_thread=True)
    info = cam.get_camera_info()
    K, D = np.array(info.k).reshape(3,3), np.array(info.d)
    objects = []
    flying = False

    def goto(x, y, z):
        nonlocal flying
        if not inside((x,y)) or not 1 <= z <= H:
            raise ValueError('Outside flight area')
        if flying and (not drone.is_armed() or 'OFFBOARD' not in str(drone.flight_mode()).upper()):
            raise RuntimeError('Manual control')
        task = drone.navigate('map', x=float(x), y=float(y), z=float(z), speed=0.45, yaw=0.0)
        try:
            task.wait(timeout=30)
            pos = drone.get_position('map')
            if np.linalg.norm([pos.x-x,pos.y-y,pos.z-z]) > 0.18:
                raise RuntimeError('Navigation failed')
        except BaseException:
            task.cancel()
            raise
        flying = True
        time.sleep(0.4)

    def read():
        msg = cam.get_image_msg()
        if msg is None or K[0,0] <= 0 or K[1,1] <= 0:
            raise RuntimeError('Camera not ready')
        img = CvBridge().imgmsg_to_cv2(msg, 'bgr8')
        tr = tf.lookup_transform('map', msg.header.frame_id, Time.from_msg(msg.header.stamp)).transform
        t, q = tr.translation, tr.rotation
        o = np.array([t.x,t.y,t.z])
        R = Rotation.from_quat([q.x,q.y,q.z,q.w])
        found = []
        for color, c, uv in detect(img):
            u,v = cv2.undistortPoints(np.array(uv).reshape(1,1,2), K, D)[0,0]
            d = R.apply([u,v,1])
            if d[2] < -0.1:
                found.append((color,c,d))
        return img, o, found

    def known(p):
        return any(np.hypot(p[0]-a['x'], p[1]-a['y']) < 0.2 for a in objects)

    def locate(o, d, o2, d2):
        # Пересечение двух лучей: высота объекта тоже определяется.
        t = np.linalg.lstsq(np.column_stack((d,-d2)), o2-o, rcond=None)[0]
        a, b = o+t[0]*d, o2+t[1]*d2
        p = (a+b)/2
        if min(t)>0 and np.linalg.norm(np.cross(d,d2))>0.08 and np.linalg.norm(a-b)<0.04:
            if inside(p) and -0.05 <= p[2] <= 0.45:
                return p

    time.sleep(2)
    if drone.is_armed():
        raise RuntimeError('Start from ground')
    home = tf.lookup_transform('map','map_aruco_1',Time()).transform.translation
    pos = drone.get_position('map')
    if np.hypot(pos.x-home.x,pos.y-home.y)>0.2 or abs(pos.z)>0.25:
        raise RuntimeError('Start on marker 1')
    read()  # проверить камеру и TF до взлёта
    out = Path('run_' + str(time.time_ns()))
    out.mkdir()
    start = time.monotonic()
    try:
        led.fill(255,255,255)
        goto(home.x,home.y,H)
        for row,y in enumerate(np.linspace(0,Y,int(np.ceil(Y/STEP))+1)):
            xs = np.linspace(0,X,int(np.ceil(X/STEP))+1)
            if row % 2:
                xs = xs[::-1]
            for x in xs:
                if time.monotonic()-start > 400:
                    break
                goto(x,y,H)
                img,o,found = read()
                if not found:
                    continue
                goto(x+0.25 if x+0.25<=X else x-0.25,y,H)
                _,o2,other = read()
                for color,c,d in found:
                    for color2,c2,d2 in other:
                        if color != color2:
                            continue
                        p = locate(o,d,o2,d2)
                        if p is None or known(p) or time.monotonic()-start>400:
                            continue
                        goto(p[0],p[1],H)
                        goto(p[0],p[1],1)
                        led.fill(*RGB[color])
                        time.sleep(3.2)
                        pos = drone.get_position('map')
                        if not drone.is_armed() or 'OFFBOARD' not in str(drone.flight_mode()).upper():
                            raise RuntimeError('Flight interrupted')
                        if np.linalg.norm([pos.x-p[0],pos.y-p[1],pos.z-1]) > 0.15:
                            led.fill(255,255,255)
                            goto(p[0],p[1],H)
                            continue
                        photo,origin,hits = read()
                        best = None
                        for col,contour,ray in hits:
                            xy = plane(origin,ray,p[2])
                            error = np.linalg.norm(xy[:2]-p[:2])
                            if col==color and error<0.15 and (best is None or error<best[0]):
                                best = (error,contour,xy)
                        led.fill(255,255,255)
                        if best is not None and inside(best[2]) and not known(best[2]):
                            i = len(objects)+1
                            name = f'object_{i}.jpg'
                            cv2.drawContours(photo,[best[1]],-1,(0,255,0),2)
                            if cv2.imwrite(str(out/name),photo):
                                objects.append(dict(id=i,color=color,x=round(float(best[2][0]),3),
                                                    y=round(float(best[2][1]),3),image=name))
                        goto(p[0],p[1],H)
                        break
        goto(home.x,home.y,H)
        drone.land()
        for i in range(150):
            if not drone.is_armed():
                break
            time.sleep(0.2)
    finally:
        if not drone.is_armed():
            led.clear()
        if drone.is_armed() and 'OFFBOARD' in str(drone.flight_mode()).upper():
            drone.land()
        elapsed = flight_time(start)
        print("Время полёта:", elapsed, "сек.")
        report = dict(objects_count=len(objects),objects=objects,flight_time_s=elapsed)
        text = json.dumps(report,indent=2)
        print(text)
        (out/'report.json').write_text(text)
        for name in ['mission.py','hsv_setup.py','shape_setup.py']:
            shutil.copy(Path(__file__).parent/name,out/name)
        shutil.make_archive(str(out),'zip',root_dir=out.parent,base_dir=out.name)


if __name__ == '__main__':
    main()

