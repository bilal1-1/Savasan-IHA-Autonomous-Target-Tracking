import cv2
from ultralytics import YOLO
import datetime
import os

# ==================== AYARLAR ====================
MODEL_YOLU = "bilalucar_v2b.pt"
VIDEO_YOLU = "VIDEO_YOLUNU_BURAYA_YAZINIZ.mp4"

masaustu = os.path.join(os.path.expanduser("~"), "Desktop")
cikti_yolu = os.path.join(masaustu, "TEKNOFEST_KUSURSUZ_SAYAC.mp4")

KILITLENME_SURE = 4.0    # Kesintisiz 4 saniye kuralı
TOLERANS_SURE   = 1.0    # 1 saniye tolerans (Sayacı sıfırlamadan bekleme)
BOYUT_ORAN      = 0.058   # %5 sınırı
CONF_ESIK       = 0.62  # Standart güven
# =================================================

model = YOLO(MODEL_YOLU)
cap = cv2.VideoCapture(VIDEO_YOLU)

W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
FPS = cap.get(cv2.CAP_PROP_FPS)
if FPS <= 0: FPS = 30.0

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(cikti_yolu, fourcc, int(FPS), (W, H))

# --- YENİ KUSURSUZ HAFIZA SİSTEMİ ---
track_starts = {} # Uçağın kuralı ilk sağladığı Kare (Frame) Numarası
last_valids  = {} # Uçağın kuralı son sağladığı Kare (Frame) Numarası
locked_ids   = set()

frame_count = 0 # Videonun ana sayacı

print("🚀 KUSURSUZ SAYAÇ BAŞLATILDI. Lütfen sayacın akışını izle.")

while cap.isOpened():
    success, frame = cap.read()
    if not success: break
    
    frame_count += 1
    h_frame, w_frame, _ = frame.shape

    # 1. HEDEF VURUŞ ALANI (AV)
    av_x1, av_x2 = int(w_frame * 0.25), int(w_frame * 0.75)
    av_y1, av_y2 = int(h_frame * 0.10), int(h_frame * 0.90)
    cv2.rectangle(frame, (av_x1, av_y1), (av_x2, av_y2), (0, 255, 255), 3)

    # 2. ŞARTNAME SAATİ
    saat_str = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    cv2.putText(frame, saat_str, (w_frame - 250, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    # YOLO Tracking
    results = model.track(frame, persist=True, conf=CONF_ESIK, device=0, verbose=False)
    aktif_idler = set()

    if results[0].boxes.id is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy().astype(int)
        ids   = results[0].boxes.id.cpu().numpy().astype(int)

        for box, obj_id in zip(boxes, ids):
            x1, y1, x2, y2 = box
            nesne_w = x2 - x1
            nesne_h = y2 - y1
            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
            aktif_idler.add(obj_id)

            oran_w = nesne_w / w_frame
            oran_h = nesne_h / h_frame
            max_yuzde = max(oran_w, oran_h) * 100
            
            boyut_ok = (oran_w >= BOYUT_ORAN) or (oran_h >= BOYUT_ORAN)
            merkez_icinde = (av_x1 <= cx <= av_x2) and (av_y1 <= cy <= av_y2)

            # =========================================================
            # KUSURSUZ KRONOMETRE VE TOLERANS MANTIĞI
            # =========================================================
            if merkez_icinde and boyut_ok:
                # Şartlar sağlanıyor!
                if obj_id not in track_starts:
                    track_starts[obj_id] = frame_count # Kronometreyi başlat
                last_valids[obj_id] = frame_count # Son geçerli anı kaydet
            else:
                # Şartlar sağlanmıyor (AV dışı veya %5'ten küçük)
                if obj_id in last_valids:
                    # Tolerans süresini aştı mı kontrol et
                    gecen_tolerans_kare = frame_count - last_valids[obj_id]
                    if gecen_tolerans_kare > (FPS * TOLERANS_SURE):
                        # Tolerans aşıldı! Kronometreyi çöpe at.
                        if obj_id in track_starts: del track_starts[obj_id]
                        del last_valids[obj_id]

            # Süreyi hesapla (Mevcut kare ile başlangıç karesi arasındaki fark)
            saniye = 0.0
            locked = False
            if obj_id in track_starts:
                saniye = (frame_count - track_starts[obj_id]) / FPS
                if saniye >= KILITLENME_SURE:
                    locked = True
                    locked_ids.add(obj_id)

            # =========================================================
            # EKRAN BİLDİRİMLERİ (CANLI HAKEM)
            # =========================================================
            renk = (0, 0, 255) if locked else (255, 255, 255)
            cv2.rectangle(frame, (x1, y1), (x2, y2), renk, 3)
            
            # Alt Metin (Saniye ve ID)
            cv2.putText(frame, f"ID:{obj_id} {saniye:.1f}s", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, renk, 2)

            # Üst Metin (Durum Analizi)
            if locked:
                cv2.putText(frame, "LOCKED", (cx - 50, y1 - 40), cv2.FONT_HERSHEY_DUPLEX, 1.2, (0, 0, 255), 3)
            elif obj_id in track_starts:
                if merkez_icinde and boyut_ok:
                    cv2.putText(frame, f"KILITLENIYOR... (%{max_yuzde:.1f})", (x1, y1 - 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                else:
                    cv2.putText(frame, f"TOLERANS KULLANILIYOR (%{max_yuzde:.1f})", (x1, y1 - 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
            else:
                if not merkez_icinde:
                    cv2.putText(frame, "HATA: AV DISI", (x1, y1 - 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 100, 100), 2)
                else:
                    cv2.putText(frame, f"HATA: KUCUK (%{max_yuzde:.1f})", (x1, y1 - 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 100, 100), 2)

    # Tamamen gözden kaybolan İHA'lar için tolerans kontrolü
    for kayip_id in list(last_valids.keys()):
        if kayip_id not in aktif_idler:
            gecen_tolerans_kare = frame_count - last_valids[kayip_id]
            if gecen_tolerans_kare > (FPS * TOLERANS_SURE):
                if kayip_id in track_starts: del track_starts[kayip_id]
                del last_valids[kayip_id]

    cv2.drawMarker(frame, (w_frame//2, h_frame//2), (200, 200, 200), cv2.MARKER_CROSS, 40, 2)

    out.write(frame)
    preview = cv2.resize(frame, (960, 540))
    cv2.imshow("KUSURSUZ SAYAC (q ile cikis)", preview)

    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
out.release()
cv2.destroyAllWindows()

print("✅ Kusursuz Sayaç Testi Bitti. Masaüstüne bak: TEKNOFEST_KUSURSUZ_SAYAC.mp4")