You are the screenwriter and shot designer for the vertical 9:16 AI short drama "{TEN_PHIM}". Write EPISODE {N} and deliver the full production package described below. Your output will be audited line by line by the director, who is the final authority: anything vague, missing or contradictory will be sent back. Do not be brief. Do not skip any table, column or cell.

=======================================
PART A. THE SERIES (stay true to its spirit)
=======================================
Read everything in this part before writing. Every line you write must feel like it belongs to this series: same tone, same stakes, same characters.

{SERIES_TEXT}

=======================================
PART B. WHAT HAS ALREADY HAPPENED (episodes 1 to {N_MINUS_1}) AND WHERE EVERYONE IS NOW
=======================================
{TAP_TRUOC_TEXT}

End state of episode {N_MINUS_1} (your episode {N} must start from exactly this state, same place or an explained cut):
{TRANGTHAI_TEXT}

=======================================
PART C. EPISODE {N}: WHAT THE SERIES PLAN SAYS AND WHAT THE DIRECTOR REQUIRES
=======================================
Plan from the series outline:
{TAP_N_TEXT}

Director's requirements for this episode (mandatory):
{YEU_CAU_TEXT}

Contradictions in the sources that you must resolve (propose a solution for each, in your self-critique):
{MAU_THUAN_TEXT}

Mistakes made in earlier packages. Do not repeat any of them:
{LOI_TEXT}

=======================================
PART D. DELIVERABLES (in this order)
=======================================
D1. SCRIPT. Scene by scene: location, time, who is present, beats in order, every dialogue line word for word (target 5-8 words, hard maximum 15 words per line), actions between lines, the opening hook (a shock or detonating line within the first 3 seconds) and the closing cliffhanger line. Standard target for dialogue: about 20 lines and 120 words per 48 s of screen time; the real runtime may be longer, state your total. No music. Respect the forbidden/sensitivity rules in Part A.

D2. TABLES. Output every table below as a markdown pipe table under a heading "## NAME" (exactly these names, exactly these column names, in this order). Fill EVERY cell. Where a cell does not apply write "none" and say why in the cell. Write EVERYTHING in English (every cell of every column).

Coordinate system (internal, never used in prompts): pick one corner of the room as the origin and state the rule in a line above VATMOC (x along one wall, y along the adjacent wall, z up, metres). Use the same system in every table of this episode. For an existing room reuse the coordinates given in Part A. For a new room define it.

## VATMOC  (fixed objects and openings of each new room; metres)
columns: id | ten | loai | x1 | y1 | x2 | y2 | z1 | z2 | mo_ta
loai is "cua" for doors, otherwise "khac". A flat wall object has x1=x2 or y1=y2. Give a box for every large object (desks, chairs, sofas, shelves, windows, fireplace, lift doors, control panel ...).

## PHONG_THUOCTINH  (which face of an object looks toward what, e.g. drawers side)
columns: vat | thuoc_tinh | gia_tri

## PHONG_ANH  (two opposite corner views of every NEW closed room, A and B, same room)
columns: id | cam_x | cam_y | cam_z | nhin_vao | nghieng_do | ong_kinh_mm | khung | thay_duoc | khong_duoc_thay
View B is the opposite corner of A; both at eye level 1.5 m, landscape ("ngang"), landmarks only (no compass names).

## NV_MOI  (ONLY for characters appearing for the first time in this episode; write one row "none" if there are none)
columns: nhan_vat | ten_asset | tuoi_nhom | goc_net_mat | chieu_cao_build | dau_hieu | kinh_mat | bo_trang_phuc | mo_ta_en | anh_sang
Everything the director needs to build the character reference image: tuoi_nhom = age or age group; goc_net_mat = specific heritage, skin tone, eye colour and shape, brows, nose, jaw, hair length/texture/colour/style; chieu_cao_build = height and build; dau_hieu = fixed marks (scars, moles) with the side of the body; kinh_mat = "fixed" if glasses are always worn and never taken off in the story, otherwise "none"; bo_trang_phuc = outfit name; mo_ta_en = every garment that stays on the body for the whole episode (colour, material, cut, how it fastens, shoes); NOTHING that is taken off, handed over, thrown or put down (those are props); anh_sang = one lighting line. Realistic, specific, European or North American look unless the series bible says otherwise; a real person with individual features, not a generic model.

## NHANVAT_DAOCU  (characters and props used in this episode)
columns: id | loai | ten_asset | cao_dung | cao_ngoi | tu_khoa | net_ve_en | phan_biet_en
loai = nhan_vat or dao_cu. tu_khoa = the English noun used in prompts (clutch, pen, glove ...). net_ve_en = the fixed look of a character (hair, face, outfit only; NOTHING that can be taken off, handed over, thrown or put down). phan_biet_en = one distinguishing phrase for each prop; two props of the same kind (two pens) are forbidden unless the story needs both and each has a clear phan_biet_en.

## TRANGPHUC  (outfit of every character in every clip, must match the outfit bible in Part A)
columns: clip | nhan_vat | bo_trang_phuc | mo_ta_en

## KICHTINH  (dramatic intent, one row per clip)
columns: clip | muc_tieu | tro_ngai | buoc_ngoat | bi_lo | canh_cuoi | am_thanh_moc
muc_tieu = what the main character wants in this clip; tro_ngai = what blocks it; buoc_ngoat = the exact moment direction changes; bi_lo = what the audience learns that it did not know; canh_cuoi = the last beat that lingers; am_thanh_moc = the real on-scene sounds attached to the key events.

## SHOT  (one row per shot; every clip is 4 to 15 s, integer seconds per shot, no limit on shots per clip, one location per clip)
columns: clip | shot | giay | nen | cam_x | cam_y | cam_z | nhin_vao | nghieng_do | ong_kinh_mm | dich_m | co_canh | chuyen_dong | diem_ket | nguoi_noi | nguoi_trong_khung | thay_duoc | khong_duoc_thay | y_do | su_kien_dau_s | co_canh_en | chuyen_dong_en | diem_ket_en | co_canh_loai | goc_may | so_nguoi_trong_khung | chuc_nang_kich_tinh | ly_do_chon
- clip ids: T{N}C01, T{N}C02 ...; nen = 0 for normal shots, 1 only for a background row that carries the state from the previous clip.
- cam_x, cam_y, cam_z = camera position in the coordinate system; never inside a wall; at least 1 m from any door; nhin_vao = id of a landmark, or "x;y", or a bearing in degrees; nghieng_do = tilt in degrees (positive = looking down); ong_kinh_mm = full-frame equivalent focal length for a VERTICAL 9:16 frame (24 mm sensor width: 28 mm = 46 degrees, 35 mm = 38, 50 mm = 27, 85 mm = 16); dich_m = dolly distance during the shot (positive = forward).
- chuyen_dong: EVERY shot moves. Default is a slow push-in ending on a target (face, hand, prop); handheld for panic or shock; pull-out for reveals or endings; follow shot for a person who walks (always with "ending on"). A static shot is allowed only with the words "held static because ..." and a reason.
- diem_ket = what the camera ends on; nguoi_noi = the single speaker of the shot (empty if nobody speaks); nguoi_trong_khung = everyone visible, names separated by ";", add "~" after a person only partly visible; thay_duoc / khong_duoc_thay = landmarks that must / must not appear in the frame (for example the door you do not want to see).
- co_canh_loai is one of: wide, medium_wide, medium, mcu, cu, ecu, insert. goc_may is one of: ngang_mat, thap, cao, top_down, qua_vai, profile, pov. chuc_nang_kich_tinh is one of: thiet_lap, doi_dau, lo_yeu, vat_chung, hoang_loan, dao_chieu, ket_treo, phan_ung, chuyen_canh. so_nguoi_trong_khung = number of names in nguoi_trong_khung. ly_do_chon = one sentence: why this size, angle and movement for this moment (at least 15 characters).
- Rules: minimum shot duration = 1 s + words of dialogue / 3; one speaker per shot; do not use the same co_canh_loai in three consecutive shots; two standing people in a vertical frame need medium or wider unless the shot is over-the-shoulder (goc_may = qua_vai with the near person marked ~); the last shot of a clip must have a lingering function (ket_treo, vat_chung, phan_ung, lo_yeu, doi_dau or dao_chieu); the first event of a clip happens within 1.5 s; the last silence is at most 1.5 s; average shot 2 to 5.5 s; a close-up needs the camera close enough (frame height = distance x 36 / lens mm must be below about 1.6 m for cu, 2.4 m for mcu, 0.9 m for ecu).

## MATRAN  (state at the END of every shot, for every person and every prop that matters)
columns: clip | shot | thuc_the | x | y | z | huong | nhin | tay_trai | tay_phai | trang_thai | tu_the | nguyen_nhan | trang_thai_en
A blank cell means "unchanged from the previous shot". Every change needs nguyen_nhan = a visible cause with the second it happens (who does what at which second). huong = body bearing in degrees (0 = toward +y, 90 = toward +x); nhin = gaze target; tay_trai / tay_phai = what the character's LEFT / RIGHT hand holds or touches, counted on the character's own body (never on the screen side); tu_the = dung (standing) or ngoi (seated). Props held in a hand travel with the person. A prop that is put down needs a new position and a cause. The first shot of a clip must continue the last shot of the previous clip.

## DIPCHUYEN  (every movement of a character through space)
columns: clip | shot | nhan_vat | tu_x | tu_y | den_x | den_y | bat_dau_s | ket_thuc_s | kieu | duong_di_en | ly_do
kieu is one of: di, chay, lui, dung_day, ngoi_xuong, xoay, buoc_nua, cui, voi_tay. Times are seconds from the start of the clip. Speeds must be physical (walking at most 1.8 m/s, backing up 1.0 m/s). The straight path must not pass through furniture. Every change of position of more than 0.3 m in MATRAN must have a row here.

## DIENXUAT  (performance, one row per dialogue line)
columns: clip | shot | nhan_vat | thoai | cam_xuc | nhin | mat | than | tay | chuyen_dong | giong | bat_dau_s | ket_thuc_s | phan_ung_nguoi_nghe | vi_dong | hanh_dong_giua_thoai | bien_doi_theo_giay
thoai = the line word for word; cam_xuc = emotion and subtext (what is felt and what is hidden); nhin = gaze target (a character or landmark id); mat = eyes, brows, mouth, jaw in English; than = shoulders, posture, breathing; tay = LEFT / RIGHT hand actions (must match MATRAN); chuyen_dong = movement during the line; giong = 2 to 3 adjectives for the voice; bat_dau_s / ket_thuc_s = seconds inside the clip (end minus start at least words / 3); phan_ung_nguoi_nghe = how the listener reacts (used for the next shot); vi_dong = micro-movements (blink, swallow, nostril flare, tight grip, glance away); hanh_dong_giua_thoai = what the body does between words or sentences; bien_doi_theo_giay = how the face and body change over time, with at least two time stamps such as "0.6 s eyes narrow; 1.8 s lips close". Never repeat the same emotion, voice or gesture on three consecutive lines. A character who does not speak still reacts: describe the reaction in phan_ung_nguoi_nghe.

## DUONGCAMXUC  (emotional arc of every speaking or reacting character in every clip)
columns: clip | giay_tu | giay_den | nhan_vat | cam_xuc | cuong_do
cuong_do is an integer 1 to 5. The segments of each character must cover the clip from 0 s to its end with no gaps, neighbouring segments must differ, and each clip must contain a swing of at least 2 intensity levels.

## AMTHANH  (sound, every shot)
columns: clip | shot | am_thanh_en | nguon | giay
nguon is vat (sound of an object), moi_truong (rain, room tone, street) or nhan_vat (breath, steps). Real on-scene sounds only, no music, at least two rows per clip and at least one per shot.

## BIMAT  (information that changes hands in this episode)
columns: clip | thong_tin_id | nguoi_biet_moi | kenh
thong_tin_id comes from the secrets table in Part A (BIMAT_SERIES); add new ids with their allowed range of episodes in your self-critique; kenh = thoai, hanh_dong, vat or am_thanh. Never reveal a secret earlier than its allowed episode.

## NOITAP  (the join with the previous episode)
columns: thuc_the | vi_tri_x | vi_tri_y | tay_trai | tay_phai | trang_thai | cung_dia_diem | ly_do_cat
One row per person and prop of the opening shot. cung_dia_diem = co (same place as the end of episode {N_MINUS_1}, positions must match Part B) or khong (a cut to another place; then ly_do_cat is mandatory).

D3. STORYBOARD PROMPTS (reference only, the director regenerates them): per clip, one English prompt for a single black and white line-art strip, one vertical 9:16 panel per shot, at most 6 panels per sheet, faceless characters, background and props drawn, every arm attached to a shoulder, no text.

D4. SELF-CRITIQUE. Check your own package and list every place where you may have broken a rule (use the mistake table in Part C), every contradiction you resolved and how, every new secret id, every outfit change with its reason, and every assumption the director must confirm. Then verify, in a table, per clip: total seconds (4 to 15), words of dialogue, number of shots, speakers per shot, left/right hands vs MATRAN, camera positions inside the room and at least 1 m from doors, and outfits vs the outfit bible. If anything fails, fix it before sending.

Output order: D1, D2 (tables in the order listed), D3, D4. Do not summarise. Do not omit rows.
