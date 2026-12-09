"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    muc_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"].strip()
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")
            continue
        p = L["phieu"].get(cid)
        if not p:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"phiếu {cid} không tồn tại")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} của {p['person_id']}, clip ghi {r['person_id']}")
            continue
        ly_do = []
        if p.get("trang_thai") == "da_rut":
            ly_do.append("da_rut")
        thieu = [k for k in muc_tick if p.get(k) != "1"]
        if thieu:
            ly_do.append("thiếu " + ",".join(thieu))
        if p.get("nguoi_tick") != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p.get('nguoi_tick')}")
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_nguoi = defaultdict(set)
    dem = Counter()
    for r in L["manifest"]:
        sp = L["chia_tap"].get(r["file"], "").strip()
        if sp:
            if r["source"] == "synth" and sp == "test":
                flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3",
                     "dữ liệu synthetic nằm trong tập test")
            if r["person_id"]:
                tap_nguoi[r["person_id"]].add(sp)
        if r["source"] == "real":
            pk = L["nguoi"].get(r["person_id"], {}).get("phu_kien", "")
            dem[(pk, r["light"])] += 1

    for pid, sps in sorted(tap_nguoi.items()):
        if len(sps) > 1:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} có clip ở nhiều tập: {', '.join(sorted(sps))}")

    mt = L["muc_tieu"]
    muc_tieu = mt["muc_tieu_moi_o"]
    for pk in mt["hang"]:
        for lt in mt["cot"]:
            n = dem[(pk, lt)]
            if n < muc_tieu:
                flag("hoso", "ma_tran", f"{pk}|{lt}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {lt}: {n} clip thật < mục tiêu {muc_tieu}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    # sự kiện -> (cột nhãn frame, giá trị tương ứng)
    COT_SK = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}

    for clip in sorted(set(L["frames"]) | set(L["events"])):
        nhan = {int(r["frame"]): r for r in L["frames"].get(clip, [])}

        # --- nhãn frame ngoài tập GIA_TRI (kể cả ô trống) -> gia_tri_khong_hop_le, báo theo đoạn
        for cot, hop_le in GIA_TRI.items():
            sai = defaultdict(list)
            for f, r in nhan.items():
                v = (r.get(cot) or "").strip()
                if v not in hop_le:
                    sai[v].append(f)
            for v, fs in sai.items():
                for a, b in gop_frame(fs):
                    flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                         f"{cot}='{v}' không thuộc {hop_le} ({b-a+1} frame)")

        # --- chuẩn hoá sự kiện: start<=end (dòng đảo đã do checker cơ bản báo, ở đây chỉ dùng để tính phủ)
        evs = []
        for e in L["events"].get(clip, []):
            ten = e["event"].strip()
            s, t = int(e["start"]), int(e["end"])
            if ten not in COT_SK:
                flag("dms", clip, f"{min(s,t)}-{max(s,t)}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"dòng {e['row']}: event='{ten}' không thuộc {SU_KIEN}")
                continue
            evs.append(dict(row=e["row"], ten=ten, s=min(s, t), t=max(s, t), dao=t < s))

        # --- hai sự kiện cùng loại chồng nhau -> chong_lan
        for ten in COT_SK:
            ds = sorted((e for e in evs if e["ten"] == ten), key=lambda e: (e["s"], e["t"]))
            for i, e1 in enumerate(ds):
                for e2 in ds[i + 1:]:
                    if e2["s"] > e1["t"]:
                        break
                    flag("dms", clip, f"{e2['s']}-{min(e1['t'], e2['t'])}", "chong_lan", "cao", "DMS",
                         f"dòng {e1['row']} ({e1['s']}-{e1['t']}) và dòng {e2['row']} ({e2['s']}-{e2['t']}) cùng {ten} chồng nhau")

        if not nhan:
            continue

        # --- a) trong sự kiện: nhãn frame phải khớp
        for e in evs:
            if e["dao"]:
                continue          # end < start: đã có cờ end_nho_hon_start, không đoán khoảng
            if e["t"] - e["s"] + 1 < SO_FRAME_TOI_THIEU[e["ten"]]:
                continue          # quá ngắn: đã có cờ su_kien_qua_ngan (vd. một lần chớp mắt), tránh cờ trùng
            cot, gt = COT_SK[e["ten"]]
            trong = [f for f in range(e["s"], e["t"] + 1) if f in nhan]
            if not trong:
                flag("dms", clip, f"{e['s']}-{e['t']}", "su_kien_vs_frame", "cao", "DMS",
                     f"dòng {e['row']}: {e['ten']} nằm ngoài các frame có nhãn")
                continue
            if e["ten"] == "eyes_closed":
                mo = [f for f in trong if nhan[f]["eye"].strip() == "open"]
                for a, b in gop_frame(mo):
                    flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed {e['s']}-{e['t']} nhưng eye=open {b-a+1} frame")
            else:
                khop = sum(1 for f in trong if nhan[f][cot].strip() == gt)
                if 2 * khop < len(trong):
                    flag("dms", clip, f"{e['s']}-{e['t']}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: {e['ten']} nhưng chỉ {khop}/{len(trong)} frame {cot}={gt}")

        # --- b) đoạn nhãn frame đủ dài mà không có sự kiện cùng loại phủ >= một nửa
        for ten, (cot, gt) in COT_SK.items():
            fs = [f for f, r in nhan.items() if r[cot].strip() == gt]
            for a, b in gop_frame(fs):
                dai = b - a + 1
                if dai < SO_FRAME_TOI_THIEU[ten]:
                    continue
                phu = set()
                for e in evs:
                    if e["ten"] == ten:
                        phu.update(range(max(a, e["s"]), min(b, e["t"]) + 1))
                if 2 * len(phu) < dai:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {dai} frame, sự kiện {ten} chỉ phủ {len(phu)} frame")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    TI_LE, DOAN_MIN = 0.45, 5
    for clip, rows in L["frames"].items():
        doan_mat = []                                   # (a, b, mat, muc_mo, ear_tb)
        for mat in ("mattrai", "matphai"):
            ear = {}
            for r in rows:
                f = int(r["frame"])
                e = ear_mat(diem_dung_duoc(L, clip, f), mat)
                if e is not None:
                    ear[f] = (r["eye"].strip(), e)
            mo = [e for y, e in ear.values() if y == "open"]
            if not mo:
                continue
            muc_mo = statistics.median(mo)              # mức mở riêng của người trong clip (kính -> thấp)
            thap = [f for f, (y, e) in ear.items() if y == "open" and e < TI_LE * muc_mo]
            for a, b in gop_frame(thap):
                if b - a + 1 >= DOAN_MIN:
                    tb = statistics.mean(ear[f][1] for f in range(a, b + 1) if f in ear)
                    doan_mat.append((a, b, mat, muc_mo, tb))
        # gộp đoạn của hai mắt chồng nhau thành một cờ
        doan_mat.sort()
        nhom = []
        for d in doan_mat:
            if nhom and d[0] <= nhom[-1][1] + 1:
                nhom[-1][1] = max(nhom[-1][1], d[1]); nhom[-1][2].append(d)
            else:
                nhom.append([d[0], d[1], [d]])
        for a, b, ds in nhom:
            ct = "; ".join(f"{m}: EAR~{tb:.2f} < {TI_LE:.0%} mức mở {mm:.2f}" for _, _, m, mm, tb in ds)
            flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 f"eye=open {b-a+1} frame nhưng {ct} -> nhãn sai hay điểm sai (lóa kính)?")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    loi = defaultdict(lambda: defaultdict(dict))  # (clip, quy_tac) -> {frame: chi_tiet}

    for (clip, frame), rows in sorted(L["diem"].items()):
        nhom = defaultdict(list)
        co_sk = set()
        occ_out = []
        for r in rows:
            nhom[r["group"]].append(r["point_id"].strip())
            if r["skeleton"].strip():
                co_sk.add(r["skeleton"].strip())
            if r["occluded"].strip() == "1" and r["outside"].strip() == "1":
                occ_out.append(r["point_id"].strip())

        trung = []
        for g, pids in sorted(nhom.items()):
            lap = sorted(pid for pid, cnt in Counter(pids).items() if cnt > 1)
            if lap:
                trung.append(f"{g}: lặp point_id {','.join(lap)}")
        if trung:
            loi[clip]["trung_point_id"][frame] = "; ".join(trung)

        thieu_sk = [sk for sk in SKELETON if sk not in co_sk]
        if thieu_sk:
            loi[clip]["thieu_skeleton"][frame] = f"thiếu skeleton {','.join(thieu_sk)}"

        if occ_out:
            loi[clip]["occ_va_out"][frame] = f"điểm {','.join(occ_out)} vừa occluded=1 vừa outside=1"

        diem = diem_dung_duoc(L, clip, frame)
        dao = []
        for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            xt = [diem[p][0] for p in SKELETON[trai] if p in diem]
            xp = [diem[p][0] for p in SKELETON[phai] if p in diem]
            if xt and xp and statistics.mean(xt) >= statistics.mean(xp):
                dao.append(f"{trai}>={phai}")
        if dao:
            loi[clip]["dao_trai_phai"][frame] = f"đảo trái/phải theo ảnh ({', '.join(dao)})"

    for clip in sorted(loi):
        for quy_tac, khung in loi[clip].items():
            for a, b in gop_frame(khung):
                mau = khung[a]
                ct = f"{mau} ({b - a + 1} frame)" if b > a else mau
                flag("dms", clip, f"{a}-{b}", quy_tac, "cao", "Bài 3", ct)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    def ve_mat_na(segs, w, h):
        im = Image.new("L", (w, h), 0)
        dr = ImageDraw.Draw(im)
        for poly in segs or ():
            if len(poly) >= 6:
                pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)]
                dr.polygon(pts, fill=1)
        return np.asarray(im, dtype=bool)

    def giao_hop(b1, b2):
        x1, y1, w1, h1 = b1
        x2, y2, w2, h2 = b2
        return x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1

    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (int(im.get("width", 1280)), int(im.get("height", 800)))
                  for im in L["coco"].get("images", [])}

    for img_id, anns in sorted(L["anh"].items()):
        w, h = kich_thuoc.get(img_id, (1280, 800))
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        diags = [b for b in belts if b.get("attributes", {}).get("part") == "diagonal"]
        diag_seats = {b.get("attributes", {}).get("seat") for b in diags}

        # 1) person belt=fastened nhưng thiếu mặt nạ dây chéo (part=diagonal)
        for p in persons:
            at = p.get("attributes", {})
            if at.get("belt") != "fastened":
                continue
            seat = at.get("seat")
            if seat in diag_seats:
                continue
            if any(giao_hop(p["bbox"], b["bbox"]) for b in diags):
                continue
            ps = L["pose"].get(p["id"], {})
            if 6 in ps and 7 in ps:
                v6 = ps[6]["x"] != "" and ps[6]["occluded"] == "0" and ps[6]["outside"] == "0"
                v7 = ps[7]["x"] != "" and ps[7]["occluded"] == "0" and ps[7]["outside"] == "0"
                if not v6 and not v7:
                    continue
            flag("oms", img_id, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                 f"ghế {seat or '?'} belt=fastened nhưng thiếu mặt nạ seatbelt part=diagonal")

        # Vẽ mặt nạ nhị phân cho toàn bộ seatbelt trong ảnh
        ds_mask = [(b, ve_mat_na(b.get("segmentation"), w, h)) for b in belts]
        diag_masks = [(b, m) for b, m in ds_mask if b.get("attributes", {}).get("part") == "diagonal"]

        # 2) cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay
        da_bao = set()
        for p in persons:
            ps = L["pose"].get(p["id"], {})
            for pt in (10, 11):
                r = ps.get(pt)
                if not r or r["x"] == "" or r["occluded"] != "0" or r["outside"] != "0":
                    continue
                xi, yi = int(round(float(r["x"]))), int(round(float(r["y"])))
                if not (0 <= xi < w and 0 <= yi < h):
                    continue
                for b, m in diag_masks:
                    if m[yi, xi] and (b["id"], p["id"]) not in da_bao:
                        da_bao.add((b["id"], p["id"]))
                        flag("oms", img_id, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"mặt nạ dây chéo #{b['id']} phủ cổ tay Visible (điểm {pt}) của person #{p['id']} tại ({xi},{yi})")

        # 3) hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(ds_mask)):
            b1, m1 = ds_mask[i]
            a1 = int(m1.sum())
            if a1 == 0:
                continue
            for j in range(i + 1, len(ds_mask)):
                b2, m2 = ds_mask[j]
                nho = min(a1, int(m2.sum()))
                if nho == 0:
                    continue
                giao = int(np.logical_and(m1, m2).sum())
                if giao / nho > 0.30:
                    p1 = b1.get("attributes", {}).get("part", "?")
                    p2 = b2.get("attributes", {}).get("part", "?")
                    flag("oms", img_id, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ #{b1['id']} ({p1}) và #{b2['id']} ({p2}) trùng {giao/nho:.0%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img in sorted(L["anh"]):
        for a in L["anh"][img]:
            if ten[a["category_id"]] != "person":
                continue
            ann_id = a["id"]
            vi_tri = f"ann={ann_id}"
            pts = L["pose"].get(ann_id, {})
            if not pts:
                flag("oms", img, vi_tri, "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue

            occ_out = sorted(p for p, r in pts.items()
                             if r["occluded"].strip() == "1" and r["outside"].strip() == "1")
            if occ_out:
                flag("oms", img, vi_tri, "pose_occ_out", "cao", "Bài 4",
                     f"điểm {','.join(map(str, occ_out))} vừa occluded=1 vừa outside=1")

            vis = [p for p, r in pts.items()
                   if r["x"].strip() != "" and r["occluded"].strip() == "0" and r["outside"].strip() == "0"]
            con_moc_dau = any(p in pts and pts[p]["x"].strip() != "" and pts[p]["outside"].strip() == "0"
                              for p in MOC_DAU)
            scopes = {r["scope"].strip() for r in pts.values() if r["scope"].strip()}
            if len(vis) < NGUONG_POSE_VISIBLE and con_moc_dau and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img, vi_tri, "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {len(vis)}/17 điểm Visible (còn mốc đầu 1–5) nhưng thiếu UNCERTAIN_SCOPE")

            dao = []
            for r_id, l_id, nhan in ((6, 7, "vai"), (12, 13, "hông")):
                pr, pl = pts.get(r_id), pts.get(l_id)
                if (pr and pl and pr["x"].strip() != "" and pl["x"].strip() != ""
                        and pr["outside"].strip() == "0" and pl["outside"].strip() == "0"
                        and float(pl["x"]) >= float(pr["x"])):
                    dao.append(f"{nhan}: x({l_id})={pl['x']}>=x({r_id})={pr['x']}")
            if dao:
                flag("oms", img, vi_tri, "pose_dao_lr", "cao", "Bài 4",
                     "đảo L/R theo ảnh (" + "; ".join(dao) + ")")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    from cabin_chuan import mar
    # MAR là tỉ lệ (không phụ thuộc cỡ mặt): khép ~0,05; nói chuyện <= ~0,3 và dao động; ngáp ~1,0 kéo dài.
    NGUONG_MAR, DOAN_MIN = 0.5, 10
    for clip, rows in L["frames"].items():
        cao = {}
        for r in rows:
            f = int(r["frame"])
            m = mar(diem_dung_duoc(L, clip, f))         # khẩu trang -> môi Outside -> None, bỏ qua
            if m is not None and m >= NGUONG_MAR and r["mouth"].strip() != "yawn":
                cao[f] = (m, r["mouth"].strip())
        for a, b in gop_frame(cao):
            if b - a + 1 < DOAN_MIN:
                continue                                 # gai nhiễu / mép đầu-cuối của một lần ngáp đã gán
            nhan = Counter(cao[f][1] for f in range(a, b + 1) if f in cao)
            tb = statistics.mean(cao[f][0] for f in range(a, b + 1) if f in cao)
            flag("dms", clip, f"{a}-{b}", "mar_vs_nhan", "tb", "DMS × Bài 3",
                 f"MAR~{tb:.2f} >= {NGUONG_MAR} trong {b-a+1} frame nhưng mouth={dict(nhan)} -> ngáp bị bỏ sót hay nói chuyện?")

    # --- số sự kiện so với kịch bản
    kb_clip = {os.path.splitext(r["file"])[0]: r["scenario"] for r in L["manifest"]}
    for clip in sorted(set(L["frames"]) | set(L["events"])):
        kb = L["kich_ban"].get(kb_clip.get(clip, ""))
        if not kb or not kb_clip[clip].startswith("DMS"):
            continue
        ky_vong = Counter()
        for muc in kb["su_kien_ky_vong"].replace(" ", "").split(";"):
            if "=" in muc:
                ten, so = muc.split("=", 1)
                ky_vong[ten] = int(so)
        # Không đếm sự kiện quá ngắn (chớp mắt, đã có cờ su_kien_qua_ngan) — nó không phải sự kiện thật.
        # Sự kiện gõ đảo start/end vẫn đếm: sự kiện có thật, chỉ sai thứ tự.
        da_gan = Counter()
        for e in L["events"].get(clip, []):
            ten, s, t = e["event"].strip(), int(e["start"]), int(e["end"])
            if abs(t - s) + 1 >= SO_FRAME_TOI_THIEU.get(ten, 1):
                da_gan[ten] += 1
        lech = {ten: (ky_vong[ten], da_gan[ten]) for ten in set(ky_vong) | set(da_gan)
                if ky_vong[ten] != da_gan[ten]}
        if lech:
            ct = ", ".join(f"{ten}: kịch bản {kv}, đã gán {dg}" for ten, (kv, dg) in sorted(lech.items()))
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS",
                 f"{kb_clip[clip]} ({kb['hanh_vi']}): {ct}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]
    vung = L["vung_ghe"]

    for img_id, anns in sorted(L["anh"].items()):
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        cseats = [a for a in anns if ten[a["category_id"]] == "child_seat"]

        # Xác định các person đã thuộc nhóm trùng ghế để tránh cờ chéo với seat_theo_hong
        ghe_p = defaultdict(list)
        for p in persons:
            s = p.get("attributes", {}).get("seat")
            if s:
                ghe_p[s].append(p)
        trung_ghe_ids = set()
        for ps in ghe_p.values():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                trung_ghe_ids.update(p["id"] for p in ps)

        # 1) child_seat: person nằm trong box child_seat nhưng khác seat (ghe_tre_lech)
        #    và child_seat không có trẻ cùng ghế (ghe_tre_khong_tre, mức thấp)
        lech_ids = set()
        for cs in cseats:
            cx, cy, cw, ch = cs["bbox"]
            cs_seat = cs.get("attributes", {}).get("seat")
            trong_lech = []
            for p in persons:
                px, py, pw, ph = p["bbox"]
                pcx, pcy = px + pw / 2.0, py + ph / 2.0
                if cx <= pcx <= cx + cw and cy <= pcy <= cy + ch and p.get("attributes", {}).get("seat") != cs_seat:
                    trong_lech.append(p)
                    lech_ids.add(p["id"])
                    flag("oms", img_id, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person #{p['id']} nằm trong child_seat #{cs['id']} ({cs_seat}) nhưng gán seat={p.get('attributes', {}).get('seat')}")
            co_tre = any(p.get("attributes", {}).get("seat") == cs_seat and p.get("attributes", {}).get("age") == "child"
                         for p in persons)
            if not co_tre and not trong_lech:
                flag("oms", img_id, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat #{cs['id']} tại {cs_seat} không có person child cùng ghế -> ghế trống hay thiếu nhãn trẻ? (cần mở ảnh)")

        # 2) seat theo hông: trung điểm pose 12–13 rơi vào vùng ghế khác với seat đã gán
        for p in persons:
            if p["id"] in trung_ghe_ids or p["id"] in lech_ids:
                continue
            seat = p.get("attributes", {}).get("seat")
            if not seat:
                continue
            ps = L["pose"].get(p["id"], {})
            r12, r13 = ps.get(12), ps.get(13)
            if r12 and r13 and r12["x"] != "" and r13["x"] != "" and r12["outside"] == "0" and r13["outside"] == "0":
                mx = (float(r12["x"]) + float(r13["x"])) / 2.0
                my = (float(r12["y"]) + float(r13["y"])) / 2.0
                ghe_hong = [g for g, (x1, y1, x2, y2) in vung.items() if x1 <= mx <= x2 and y1 <= my <= y2]
                if ghe_hong and seat not in ghe_hong:
                    flag("oms", img_id, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"trung điểm hông 12–13 ({mx:.1f},{my:.1f}) thuộc {ghe_hong[0]} nhưng gán seat={seat}")

        # 3) belt=fastened nhưng cả hai vai (pose 6, 7) đều không Visible -> belt_khong_can_cu
        for p in persons:
            if p.get("attributes", {}).get("belt") != "fastened":
                continue
            ps = L["pose"].get(p["id"], {})
            if 6 not in ps or 7 not in ps:
                continue
            v6 = ps[6]["x"] != "" and ps[6]["occluded"] == "0" and ps[6]["outside"] == "0"
            v7 = ps[7]["x"] != "" and ps[7]["occluded"] == "0" and ps[7]["outside"] == "0"
            if not v6 and not v7:
                flag("oms", img_id, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1 × Bài 4",
                     f"person #{p['id']} ({p.get('attributes', {}).get('seat')}) belt=fastened nhưng hai vai 6, 7 không Visible -> kiểm tra xem phải belt=unknown không")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
