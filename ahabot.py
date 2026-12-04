#Bài tập lớn: Trí tuệ nhân tạo trong kinh doanh
#Aha Chatbot
from tkinter.filedialog import test
import os, sys, re, csv, json, time, math, random, unicodedata, threading, datetime, argparse
import urllib.request, urllib.parse
from collections import Counter, defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import difflib

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("AHA_DATA_DIR", os.path.join(BASE, "data"))
LOCK = threading.RLock()

# 1. THÔNG TIN QUÁN + MENU 

INFO = {
    "ten": "Aha Cafe Tôn Thất Tùng",
    "dia_chi": "phố Tôn Thất Tùng, quận Đống Đa, Hà Nội (khu vực gần Đại học Y Hà Nội)",
    "gio_mo_cua": "07:00 – 22:00 mỗi ngày",
    "hotline": "0965561717",
    "fanpage": "https://www.facebook.com/ahacafe101tonthattung",
    "stk": "STK 0123456789 – Ngân hàng ABC – Chủ TK: AHA CAFE (thay bằng STK thật)",
    "ban_kinh_giao": "2 km",
    "phi_ship": 15000,
    "freeship_tu": 100000,
    "tien_ich": "Quán có wifi miễn phí, điều hòa mát, nhiều bàn có ổ cắm điện, phù hợp ngồi học nhóm và làm việc.",
}

GROUPS = {
    "cafe":   {"ten": "Cà phê", "emoji": "☕", "mau": "#8d6e63"},
    "tra":    {"ten": "Trà & trà trái cây", "emoji": "🍑", "mau": "#ef6c00"},
    "sinhto": {"ten": "Sinh tố & nước ép", "emoji": "🥭", "mau": "#43a047"},
    "doan":   {"ten": "Đồ ăn nhẹ", "emoji": "🍰", "mau": "#d81b60"},
}

DEFAULT_MENU = [
    ("CF01", "cafe", "Cà phê đen", 25000, 29000, "Đậm, đắng nhẹ, tỉnh táo", "ca phe den;cf den;den da"),
    ("CF02", "cafe", "Cà phê sữa", 29000, 35000, "Cà phê pha phin với sữa đặc", "ca phe sua;cf sua;nau da;ca phe nau"),
    ("CF03", "cafe", "Bạc xỉu", 32000, 38000, "Nhiều sữa, ít cà phê, dễ uống", "bac xiu;bac siu"),
    ("CF04", "cafe", "Cà phê muối", 35000, 42000, "Cà phê với lớp kem muối béo mặn", "ca phe muoi;cf muoi"),
    ("CF05", "cafe", "Cold brew cam", 45000, 52000, "Cà phê ủ lạnh với cam tươi", "cold brew;coldbrew"),
    ("TR01", "tra", "Trà đào cam sả", 45000, 52000, "Trà đào, cam, sả thơm mát", "tra dao cam sa;tra dao;dao cam sa"),
    ("TR02", "tra", "Trà vải", 42000, 49000, "Trà hoa nhài với vải thiều", "tra vai"),
    ("TR03", "tra", "Trà chanh", 30000, 36000, "Trà chanh tươi giải nhiệt", "tra chanh"),
    ("TR04", "tra", "Trà sữa trân châu", 38000, 45000, "Trà sữa với trân châu đen", "tra sua tran chau;tra sua"),
    ("SN01", "sinhto", "Sinh tố bơ", 49000, 57000, "Bơ sáp xay sữa đặc", "sinh to bo"),
    ("SN02", "sinhto", "Nước ép cam", 45000, 52000, "Cam vắt tươi 100%", "nuoc ep cam;ep cam;cam ep"),
    ("SN03", "sinhto", "Nước ép dưa hấu", 40000, 47000, "Dưa hấu ép mát lạnh", "nuoc ep dua hau;dua hau ep;ep dua hau"),
    ("DA01", "doan", "Bánh flan", 25000, 0, "Flan caramel mềm mịn", "banh flan;flan"),
    ("DA02", "doan", "Tiramisu", 39000, 0, "Bánh tiramisu cacao", "tiramisu"),
    ("DA03", "doan", "Khoai tây chiên", 39000, 0, "Khoai chiên giòn kèm sốt", "khoai tay chien;khoai tay"),
]
MENU_COLS = ["id", "nhom", "ten", "gia_M", "gia_L", "mo_ta", "tu_khoa", "con_hang"]

TOPPINGS = { 
    "Trân châu đen": (8000, ["tran chau den", "tran chau"]),
    "Thạch trái cây": (8000, ["thach trai cay", "thach"]),
    "Kem cheese": (12000, ["kem cheese", "cheese"]),
    "Pudding": (10000, ["pudding", "pu ding"]),
}

DEFAULT_PROMOS = [
    ("SV10", "Ưu đãi sinh viên", "Giảm 10% đồ uống khi xuất trình thẻ sinh viên", 1),
    ("SHIP100", "Miễn phí giao hàng", "Miễn phí giao trong bán kính 2 km cho đơn từ 100.000đ", 1),
    ("COMBO3", "Mua 3 tặng bánh", "Mua từ 3 đồ uống tặng 1 bánh flan", 1),
]
PROMO_COLS = ["ma", "ten", "mo_ta", "dang_ap_dung"]
ORDER_COLS = ["ma_don", "thoi_gian", "kenh", "ten_khach", "sdt", "hinh_thuc", "dia_chi",
              "mon", "tam_tinh", "giam_gia", "phi_ship", "tong_tien", "thanh_toan", "trang_thai", "ghi_chu"]
STATUSES = ["Mới", "Đang pha chế", "Hoàn thành", "Đã hủy"]


def P(name):
    return os.path.join(DATA_DIR, name)


def ensure_data():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(P("menu.csv")):
        with open(P("menu.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(MENU_COLS)
            for r in DEFAULT_MENU: w.writerow(list(r) + [1])
    if not os.path.exists(P("promos.csv")):
        with open(P("promos.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(PROMO_COLS)
            for r in DEFAULT_PROMOS: w.writerow(r)
    for name, cols in (("orders.csv", ORDER_COLS),
                       ("handoff.csv", ["thoi_gian", "session", "tin_nhan_cuoi", "ly_do"]),
                       ("feedback.csv", ["thoi_gian", "session", "noi_dung", "loai"]),
                       ("logs.csv", ["thoi_gian", "session", "tin_nhan", "intent", "do_tin_cay", "ms", "fallback"])):
        if not os.path.exists(P(name)):
            with open(P(name), "w", newline="", encoding="utf-8-sig") as f:
                csv.writer(f).writerow(cols)


MENU = []
PROMOS = []


def load_menu():
    global MENU, PROMOS
    ensure_data()
    MENU = []
    with open(P("menu.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            MENU.append({"id": r["id"], "nhom": r["nhom"], "ten": r["ten"], "gia_M": int(r["gia_M"] or 0),
                         "gia_L": int(r["gia_L"] or 0), "mo_ta": r["mo_ta"],
                         "tu_khoa": [normalize(x) for x in r["tu_khoa"].split(";") if x.strip()] + [normalize(r["ten"])],
                         "con_hang": r.get("con_hang", "1") != "0"})
    with open(P("promos.csv"), encoding="utf-8-sig") as f:
        PROMOS = [r for r in csv.DictReader(f)]


# 2. XỬ LÝ THÔNG TIN: chuẩn hoá teencode, viết tắt từ tin nhắn của KH
def strip_accents(s):
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

TEENCODE = {
    "k": "khong", "ko": "khong", "hok": "khong", "hong": "khong", "kh": "khong", "khg": "khong", "khong": "khong",
    "dc": "duoc", "dk": "duoc", "duoc": "duoc", "rep": "tra loi", "vs": "voi", "mk": "minh", "mik": "minh",
    "j": "gi", "r": "roi", "oke": "ok", "okie": "ok", "okla": "ok", "thanks": "cam on", "thank": "cam on",
    "tks": "cam on", "thks": "cam on", "bn": "bao nhieu", "bnhieu": "bao nhieu", "nhieu": "nhieu",
    "cf": "cf", "caphe": "ca phe", "cafe": "ca phe", "coffee": "ca phe", "sz": "size", "km": "khuyen mai",
    "ck": "chuyen khoan", "sdt": "so dien thoai", "sđt": "so dien thoai", "dt": "dien thoai", "stk": "so tai khoan",
    "ib": "inbox", "inb": "inbox", "nv": "nhan vien", "tn": "tin nhan", "dh": "don hang", "h": "gio", "hn": "ha noi",
    "bt": "binh thuong", "ntn": "nhu the nao", "vay": "vay", "vay.": "vay", "z": "vay", "v": "vay", "ok": "ok",
    "helo": "hello", "hii": "hi", "hiii": "hi", "alo": "alo", "ship": "ship", "freeship": "freeship",
    "shopee": "shopee", "g": "gi",
}

def normalize(text):
    t = strip_accents(str(text).lower())
    t = re.sub(r"(\d+)\s*k\b", lambda m: m.group(1) + "000", t)       
    t = re.sub(r"(\d+)\s*h(\d*)\b", lambda m: m.group(1) + "h" + m.group(2), t)
    t = re.sub(r"(.)\1{2,}", r"\1\1", t)                              
    t = re.sub(r"[^a-z0-9%+\s]", " ", t)
    toks = []
    for w in t.split():
        if re.fullmatch(r"\d+h\d*", w):
            toks.append(w); continue
        toks.extend(TEENCODE.get(w, w).split())
    return " ".join(toks)


STOP = {"minh", "toi", "cho", "xin", "a", "ah", "nhe", "nha", "nhi", "oi", "ban", "em", "anh", "chi", "shop",
        "quan", "ad", "la", "thi", "cai", "the", "vay", "day", "ay", "voi", "giup", "gium", "duoc", "ma", "da"}


def tokens(norm):
    return [w for w in norm.split() if w not in STOP]


def fmt(v):
    return f"{int(v):,}".replace(",", ".") + "đ"

# 3. DỮ LIỆU NLU: ENTITIES + INTENTS 
ENTITIES = {  
    "eDiaChi": ["dia chi", "o dau", "vi tri", "cho nao", "duong nao", "co so", "chi nhanh", "chi duong", "gg map", "google map", "so may"],
    "eGioMoCua": ["gio mo cua", "may gio", "mo cua", "dong cua", "gio hoat dong", "mo den", "gio lam viec", "con mo", "toi may gio"],
    "eLienHe": ["so dien thoai", "hotline", "lien he", "fanpage", "zalo", "dien thoai"],
    "eMenu": ["menu", "thuc don", "danh sach mon", "co nhung mon gi", "ban gi", "co mon gi"],
    "eNhomMon": ["ca phe", "cf", "tra", "tra trai cay", "sinh to", "nuoc ep", "ep", "banh", "do an", "an nhe", "an vat", "khoai"],
    "eGia": ["bao nhieu", "gia", "bao nhieu tien", "nhieu tien", "gia sao", "gia ca"],
    "eSize": ["size m", "size l", "ly lon", "ly nho", "ly vua", "size"],
    "eTopping": ["topping", "tran chau", "thach", "kem cheese", "cheese", "pudding"],
    "eDuong": ["it duong", "khong duong", "nhieu duong", "them duong", "50 duong", "70 duong", "duong"],
    "eDa": ["it da", "khong da", "nhieu da", "da rieng", "them da"],
    "eKhuyenMai": ["khuyen mai", "giam gia", "uu dai", "voucher", "ma giam", "sale", "combo", "tang banh", "sinh vien"],
    "eDatDon": ["dat don", "dat hang", "dat", "order", "lay", "mua", "goi mon", "book"],
    "eGiaoHang": ["ship", "giao hang", "giao tan noi", "phi ship", "freeship", "giao"],
    "eThanhToan": ["thanh toan", "chuyen khoan", "qr", "tien mat", "momo", "so tai khoan", "tra tien", "quet ma"],
    "eHuy": ["huy", "huy don", "khong dat nua", "bo don", "cancel", "khong lay nua", "doi y"],
    "eDoiDon": ["sua don", "doi sang", "doi mon", "them 1", "bot", "bo mon", "doi thanh"],
    "eNhanVien": ["nhan vien", "nguoi that", "quan ly", "tu van vien", "gap nguoi", "chuyen cho nhan vien"],
    "ePhanHoi": ["gop y", "phan anh", "khieu nai", "khong hai long", "te", "do", "lau qua", "bi sai", "bi thieu", "bi do"],
    "eDonHang": ["don", "don hang", "order"],
    "eGoiY": ["goi y", "tu van", "ngon", "uong gi", "mon nao", "an gi", "gioi thieu", "nen uong", "hot", "ban chay", "it ngot", "thanh nhe", "buon ngu", "met", "tinh tao", "mat mat", "khong uong duoc"],
    "eTienIch": ["wifi", "o cam", "dieu hoa", "cho ngoi", "cho de xe", "yen tinh", "ngoi hoc", "lam viec"],
}

INTENTS = {
    "chao_hoi": ["xin chào", "chào bạn", "hello", "hi", "alo", "chào shop", "bạn ơi", "chào quán", "hi shop ơi",
                 "có ai ở đó không", "shop ơi", "chào buổi sáng", "good morning", "hello shop", "chào ad", "hello ad ơi", "helloo shop"],
    "cam_on": ["cảm ơn", "cảm ơn bạn nhé", "thanks", "thank you", "tks shop", "ok cảm ơn", "cảm ơn nha", "mình cảm ơn",
               "tạm biệt", "bye", "hẹn gặp lại", "cảm ơn quán nhiều", "ok bạn", "vâng cảm ơn"],
    "hoi_dia_chi": ["quán ở đâu", "địa chỉ quán ở đâu", "quán nằm ở đường nào", "cho mình xin địa chỉ", "vị trí quán ở đâu vậy",
                    "quán Tôn Thất Tùng số mấy", "chỉ đường đến quán", "shop có mấy chi nhánh", "dia chi quan o dau",
                    "cho xin vị trí gg map", "quán ở chỗ nào thế", "quán gần trường y không", "đi đường nào đến quán"],
    "hoi_gio_mo_cua": ["quán mở cửa lúc mấy giờ", "mấy giờ quán đóng cửa", "giờ hoạt động của quán", "quán mở đến mấy giờ",
                       "hôm nay quán có mở không", "chủ nhật quán có mở cửa không", "sáng sớm quán mở chưa", "mấy h quán mở",
                       "quán mở cửa chưa ạ", "tối nay quán đóng cửa lúc nào", "gio mo cua the nao", "22h còn mở không",
                       "quán làm việc đến mấy giờ"],
    "hoi_lien_he": ["cho mình xin số điện thoại quán", "sdt quán là gì", "hotline của quán", "liên hệ quán bằng cách nào",
                    "quán có zalo không", "số điện thoại đặt bàn", "cho xin sdt", "link fanpage của quán",
                    "so dien thoai quan la gi", "gọi cho quán số nào", "số hotline của shop là gì"],
    "hoi_tien_ich": ["quán có wifi không", "có wifi không bạn", "quán có chỗ ngồi học bài không", "có ổ cắm điện không",
                     "quán có điều hòa không", "có phòng họp nhóm không", "ngồi làm việc cả ngày được không",
                     "quán có yên tĩnh không", "có chỗ ngồi làm việc không", "wifi quán pass là gì", "có chỗ cắm sạc không"],
    "hoi_menu": ["cho mình xin menu", "menu quán có gì", "xem menu với", "quán có những món gì", "gửi mình thực đơn",
                 "menu đồ uống", "bên bạn bán gì", "cho xem danh sách món", "menu ơi", "xin menu", "có món gì ngon không",
                 "gui menu giup minh", "quán có bán gì", "thực đơn của quán"],
    "hoi_nhom_mon": ["quán có những loại cà phê nào", "bên bạn có trà gì", "có sinh tố không", "cho mình xem các món trà",
                     "có đồ ăn nhẹ không", "có bánh ngọt không", "nước ép có những vị nào", "các món cà phê của quán",
                     "trà trái cây có những loại nào", "menu cà phê", "có nước ép không", "bên mình có bánh gì",
                     "cho xem nhóm sinh tố", "quán có các loại sinh tố nào", "quán có loại trà nào"],
    "hoi_gia": ["cà phê muối bao nhiêu tiền", "trà đào cam sả giá bao nhiêu", "giá bạc xỉu size L", "size L bao nhiêu",
                "ly này giá sao", "bao nhiêu một ly", "trà vải bao nhiêu vậy", "cho hỏi giá cà phê sữa", "cf sữa bn vậy",
                "giá một ly trà chanh", "cà phê muối size M giá nhiêu", "ly nhỏ bao nhiêu tiền", "cold brew giá bn",
                "giá cả thế nào"],
    "hoi_size_topping": ["size M với size L khác nhau thế nào", "size L bao nhiêu ml", "có thêm topping không",
                         "topping gồm những gì", "thêm trân châu bao nhiêu tiền", "có kem cheese không",
                         "trà có thêm thạch được không", "ly size M bao nhiêu ml", "khác nhau giữa size M và L",
                         "có topping gì", "them tran chau duoc k", "thêm pudding giá bao nhiêu", "topping có những loại nào"],
    "hoi_khuyen_mai": ["quán có khuyến mãi gì không", "có ưu đãi cho sinh viên không", "hôm nay có giảm giá không",
                       "có mã giảm giá không", "khuyến mãi tháng này là gì", "có combo ưu đãi không", "mua 2 ly có giảm không",
                       "sinh viên có được giảm giá không", "có voucher không", "km gi khong shop",
                       "đang có chương trình nào không", "có tặng bánh không"],
    "goi_y_mon": ["gợi ý cho mình món nào ngon", "mình không uống được cà phê thì uống gì", "có món nào ít ngọt không",
                  "tư vấn giúp mình món uống", "món nào bán chạy nhất", "mình muốn uống gì đó mát mát", "hôm nay uống gì nhỉ",
                  "gợi ý đồ uống cho dân văn phòng", "muốn uống gì đó tỉnh táo để học bài", "món nào hợp con gái",
                  "có món nào thanh nhẹ không", "đang mệt nên uống gì cho khỏe", "mon nao ngon nhat shop",
                  "giới thiệu món đặc trưng của quán"],
    "dat_don": ["mình muốn đặt đơn", "cho mình đặt 2 ly cà phê muối", "đặt hàng giúp mình", "mình lấy 1 trà đào cam sả size L",
                "order giúp mình", "cho mình 3 ly trà vải", "mình muốn đặt đồ uống", "đặt 1 bạc xỉu mang đi",
                "lấy cho mình 2 cf sữa", "book đơn cho nhóm 5 người", "mình muốn mua cà phê", "đặt đồ giao tận nơi",
                "cho minh 1 ly tra chanh", "đặt nhiều ly cho văn phòng", "em muốn gọi món", "đặt món"],
    "thanh_toan": ["quán nhận thanh toán thế nào", "có chuyển khoản được không", "cho mình xin số tài khoản",
                   "thanh toán bằng momo được không", "có nhận quét qr không", "trả tiền mặt hay chuyển khoản",
                   "stk của quán là gì", "thanh toán khi nhận hàng được không", "tt bằng gì vậy",
                   "có thanh toán bằng thẻ không", "mình chuyển khoản rồi"],
    "huy_don": ["mình muốn hủy đơn", "hủy đơn giúp mình", "mình không đặt nữa", "bỏ đơn vừa rồi", "cho mình hủy đơn hàng",
                "đơn này mình không lấy nữa", "hủy giúp mình đơn hôm nay", "mình bận rồi hủy đơn nhé",
                "huy don gium minh", "cancel đơn", "mình đổi ý không lấy nữa", "thôi không đặt nữa"],
    "doi_don": ["mình muốn sửa đơn", "đổi sang size L giúp mình", "thêm 1 ly nữa vào đơn", "bỏ món trà vải", "đổi món cho mình",
                "sửa lại đơn đặt", "mình muốn đổi địa chỉ giao hàng", "đổi thành ít đường nhé",
                "cho mình thêm một phần bánh flan", "đổi sang cà phê sữa", "bớt 1 ly", "doi sang size l", "bỏ giúp mình món này"],
    "hoi_giao_hang": ["quán có giao hàng không", "phí ship bao nhiêu", "giao tận nơi được không", "freeship từ bao nhiêu",
                      "ship đến phố Kim Liên được không", "bán kính giao hàng là bao xa", "giao hàng mất bao lâu",
                      "có ship không shop", "giao tới trường mình được không", "đơn bao nhiêu thì miễn phí ship",
                      "phi ship the nao"],
    "hoi_tinh_trang_don": ["đơn của mình đến đâu rồi", "đơn mình làm xong chưa", "bao giờ đơn mình xong",
                           "kiểm tra đơn hàng giúp mình", "mình đặt rồi sao chưa thấy", "đơn của mình có chưa", "check đơn",
                           "đơn của mình bao lâu nữa có", "don minh xong chua", "sao đơn của mình chưa có"],
    "gop_y_khieu_nai": ["mình muốn góp ý", "mình muốn phản ánh", "đồ uống hôm qua hơi nhạt", "nhân viên phục vụ rất tốt",
                        "đơn hôm qua giao lâu quá", "ly cà phê bị đổ ra ngoài", "quán đẹp đồ uống ngon lắm", "mình muốn khiếu nại",
                        "nước uống bị thiếu topping", "đồ uống bị sai so với đơn", "mình không hài lòng",
                        "phục vụ chưa nhiệt tình", "phan hoi ve chat luong"],
    "gap_nhan_vien": ["cho mình gặp nhân viên", "mình muốn nói chuyện với người thật", "chuyển cho nhân viên giúp mình",
                      "gọi quản lý giúp mình", "bạn là bot hả cho gặp người", "nhân viên ơi", "cần nhân viên hỗ trợ",
                      "mình muốn gặp tư vấn viên", "nói chuyện với quản lý", "can gap nhan vien"],
}

ENTITY_HINT = {"eDiaChi": "hoi_dia_chi", "eGioMoCua": "hoi_gio_mo_cua", "eLienHe": "hoi_lien_he", "eTienIch": "hoi_tien_ich",
               "eMenu": "hoi_menu", "eKhuyenMai": "hoi_khuyen_mai", "eThanhToan": "thanh_toan", "eHuy": "huy_don",
               "eNhanVien": "gap_nhan_vien", "eGiaoHang": "hoi_giao_hang"}
REQUIRE_ENTITY = {"huy_don": ["eHuy"], "hoi_nhom_mon": ["eNhomMon"], "thanh_toan": ["eThanhToan"], "hoi_giao_hang": ["eGiaoHang"],
                  "hoi_khuyen_mai": ["eKhuyenMai"], "hoi_size_topping": ["eSize", "eTopping"], "gap_nhan_vien": ["eNhanVien"],
                  "hoi_gia": ["eGia", "eMon"], "hoi_tinh_trang_don": ["eDonHang"],
                  "hoi_menu": ["eMenu", "eNhomMon"], "goi_y_mon": ["eGoiY"]}
FALLBACK_THRESHOLD = 0.34


class IntentClassifier:
    """TF-IDF (unigram + bigram) + cosine similarity trên các training phrase; lấy điểm cao nhất theo intent."""

    def __init__(self, data):
        self.docs = []  # (intent, feats)
        df = Counter()
        raw = []
        for intent, phrases in data.items():
            for ph in phrases:
                f = self.feats(normalize(ph))
                raw.append((intent, f)); df.update(set(f))
        n = len(raw)
        self.idf = {k: math.log((1 + n) / (1 + v)) + 1 for k, v in df.items()}
        for intent, f in raw:
            self.docs.append((intent, self.vec(f)))

    @staticmethod
    def feats(norm):
        tk = tokens(norm)
        return tk + [a + "_" + b for a, b in zip(tk, tk[1:])]

    def vec(self, feats):
        c = Counter(feats)
        v = {k: tf * self.idf.get(k, math.log(2 + 1) + 0.3) for k, tf in c.items()}
        nrm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {k: x / nrm for k, x in v.items()}

    def scores(self, norm):
        q = self.vec(self.feats(norm))
        best = defaultdict(float)
        for intent, d in self.docs:
            s = sum(w * d.get(k, 0.0) for k, w in q.items())
            if s > best[intent]: best[intent] = s
        return best


CLF = None


def build_clf():
    global CLF
    CLF = IntentClassifier(INTENTS)

# 4. TRÍCH XUẤT ENTITY: món, size, số lượng, đường/đá, topping, SĐT...
NUMW = {"mot": 1, "hai": 2, "ba": 3, "bon": 4, "tu": 4, "nam": 5, "sau": 6, "bay": 7, "tam": 8, "chin": 9, "muoi": 10}
UNIT = r"(?:ly|coc|phan|cai|chai|banh|suat|chiec)"


def has_phrase(norm, phrase):
    return re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", norm) is not None


def match_entities(norm):
    out = {}
    for ent, syns in ENTITIES.items():
        hit = [s for s in syns if has_phrase(norm, s)]
        if hit: out[ent] = hit
    return out


def find_items(norm):
    cands = []
    for it in MENU:
        for al in set(it["tu_khoa"]):
            for m in re.finditer(r"(?<![a-z0-9])" + re.escape(al) + r"(?![a-z0-9])", norm):
                cands.append((m.start(), m.end(), it))
    if not cands:  # fuzzy: so khớp cửa sổ từ với alias (>= 2 từ) để chịu lỗi chính tả như "cam xả"
        words = norm.split(); pos = 0; spans = []
        for w in words:
            spans.append((pos, pos + len(w))); pos += len(w) + 1
        for it in MENU:
            for al in set(it["tu_khoa"]):
                n = len(al.split())
                if n < 2: continue
                for i in range(len(words) - n + 1):
                    seg = " ".join(words[i:i + n])
                    if difflib.SequenceMatcher(None, seg, al).ratio() >= 0.88:
                        cands.append((spans[i][0], spans[i + n - 1][1], it))
    cands.sort(key=lambda c: (-(c[1] - c[0]), c[0]))
    chosen = []
    for c in cands:
        if all(c[1] <= x[0] or c[0] >= x[1] for x in chosen): chosen.append(c)
    chosen.sort(key=lambda c: c[0])
    return chosen


def parse_sugar_ice(seg):
    sugar = ice = None
    if re.search(r"\bdung\s+(?:cho\s+)?nhieu\s+duong", seg): sugar = "ít đường"
    elif re.search(r"\bkhong\s+duong\b", seg): sugar = "không đường"
    elif re.search(r"\bit\s+duong\b", seg): sugar = "ít đường"
    elif re.search(r"\bnhieu\s+duong\b|\bthem\s+duong\b", seg): sugar = "nhiều đường"
    else:
        m = re.search(r"\b(\d{2,3})\s*%?\s*duong\b", seg)
        if m: sugar = f"{m.group(1)}% đường"
    if re.search(r"\bda\s+rieng\b", seg): ice = "đá riêng"
    elif re.search(r"\bkhong\s+da\b", seg): ice = "không đá"
    elif re.search(r"\bit\s+da\b", seg): ice = "ít đá"
    elif re.search(r"\bnhieu\s+da\b|\bthem\s+da\b", seg): ice = "nhiều đá"
    return sugar, ice


def parse_size(seg, strict=False):
    m = re.search(r"\b(?:size|ly)\s*(m|l)\b", seg)
    if m: return m.group(1).upper()
    if re.search(r"\b(lon|big)\b", seg): return "L"
    if re.search(r"\b(vua|nho)\b", seg): return "M"
    if not strict:
        m = re.match(r"^\s*(m|l)\b", seg)
        if m: return m.group(1).upper()
    return None


def parse_qty(pre, post):
    m = re.search(r"(?:^|\s)(\d{1,2})\s*" + UNIT + r"?\s*$", pre)
    if m: return int(m.group(1))
    m = re.search(r"(?:^|\s)(" + "|".join(NUMW) + r")\s*" + UNIT + r"\s*$", pre)
    if m: return NUMW[m.group(1)]
    m = re.match(r"^\s*(?:x\s*)?(\d{1,2})\s*" + UNIT + r"\b", post)
    if m: return int(m.group(1))
    m = re.match(r"^\s*x\s*(\d{1,2})\b", post)
    if m: return int(m.group(1))
    return None


def parse_toppings(seg):
    got = []
    for name, (_, kws) in TOPPINGS.items():
        if any(has_phrase(seg, k) for k in kws): got.append(name)
    return got


ATTR_RE = re.compile(r"(?:size|sz|ly)\s*[ml]\b|\b(?:lon|vua|nho)\b|\b(?:it|khong|nhieu|them|dung)\s+(?:cho\s+)?(?:nhieu\s+)?(?:duong|da)\b|\bda\s+rieng\b|\b\d{2,3}\s*%?\s*duong\b")


def parse_order_items(norm):
    chosen = find_items(norm)
    pres, posts = [], []
    for i, (s, e, it) in enumerate(chosen):
        pres.append(None); posts.append(None)
    for i, (s, e, it) in enumerate(chosen):
        nxt = chosen[i + 1][0] if i + 1 < len(chosen) else len(norm)
        between = norm[e:nxt]
        if i + 1 < len(chosen):
            ms = list(ATTR_RE.finditer(between))
            cut = ms[-1].end() if ms else 0
            posts[i], pres[i + 1] = between[:cut], between[cut:]
        else:
            posts[i] = between
        if i == 0: pres[0] = norm[:s]
    lines = []
    for (s, e, it), pre, post in zip(chosen, pres, posts):
        qty = parse_qty(pre, post) or 1
        seg = pre + " " + post
        size = (parse_size(post) or parse_size(pre, strict=True)) if it["gia_L"] else None
        sugar, ice = parse_sugar_ice(seg)
        tops = parse_toppings(seg) if it["gia_L"] else []
        lines.append({"id": it["id"], "name": it["ten"], "qty": qty, "size": size, "sugar": sugar, "ice": ice, "toppings": tops})
    return lines


PHONE_RE = re.compile(r"(?<!\d)(?:\+?84|0)[\s.\-]?(?:3|5|7|8|9)(?:[\s.\-]?\d){8}(?!\d)")


def find_phone(text):
    m = PHONE_RE.search(text)
    if not m: return None
    d = re.sub(r"\D", "", m.group(0))
    if d.startswith("84"): d = "0" + d[2:]
    return d if len(d) == 10 else None


def extract_entities(text):
    norm = normalize(text)
    ent = match_entities(norm)
    items = parse_order_items(norm)
    if items: ent["eMon"] = [f'{l["qty"]}x {l["name"]}' + (f' ({l["size"]})' if l["size"] else "") for l in items]
    sugar, ice = parse_sugar_ice(norm)
    if sugar: ent["eDuong"] = [sugar]
    if ice: ent["eDa"] = [ice]
    ph = find_phone(text)
    if ph: ent["eSDT"] = [ph]
    return norm, ent, items

# 5. PHÂN LOẠI INTENT 

def classify(norm, ent, items):
    sc = dict(CLF.scores(norm))
    for e, intent in ENTITY_HINT.items():
        if e in ent: sc[intent] = min(1.0, sc.get(intent, 0) + 0.30)
    if "eNhomMon" in ent and not re.search(r"kiem tra|tra tien|tra loi|tra cuu|thanh toan|tra lai", norm) and not items:
        sc["hoi_nhom_mon"] = min(1.0, sc.get("hoi_nhom_mon", 0) + 0.25)
    # luật ưu tiên khi có món trong câu
    if items:
        price_q = has_phrase(norm, "bao nhieu") or has_phrase(norm, "gia") or has_phrase(norm, "nhieu tien")
        if price_q: sc["hoi_gia"] = max(sc.get("hoi_gia", 0), 0.9)
        elif re.search(r"\b(dat|order|lay|mua|goi|book|them)\b|^cho (minh|em|toi)\b", norm) or any(l["qty"] > 1 for l in items) \
                or re.match(r"^\d", norm):
            sc["dat_don"] = max(sc.get("dat_don", 0), 0.9)
    for intent_, need in REQUIRE_ENTITY.items():   # intent chỉ đáng tin khi có entity đặc trưng đi kèm
        if intent_ in sc and not any(e in ent for e in need): sc[intent_] *= 0.5
    ranked = sorted(sc.items(), key=lambda kv: -kv[1])
    top, conf = (ranked[0] if ranked else (None, 0.0))
    # "dat" + giao tận nơi nhưng không có món -> vẫn là đặt đơn
    if conf < FALLBACK_THRESHOLD: top = None
    return top, round(conf, 3), ranked[:5]

# 6. QUẢN LÝ HỘI THOẠI
SESSIONS = {}
NOTIFS = []  
YES = {"ok", "dong y", "xac nhan", "chot", "dung roi", "vang", "uh", "u", "co", "dung", "dat di", "xac nhan dat", "xac nhan don"}
NO = {"khong", "thoi", "khong can", "khong them", "het roi", "du roi", "xong", "xong roi", "khong co", "khong them nua", "chi vay thoi"}

def new_session(sid):
    return {"id": sid, "state": "IDLE", "cart": [], "slots": {}, "fb": 0, "handoff": False, "student": False,
            "bad_phone": 0, "bad_other": 0, "last_order": None, "ordered": [], "idx": None, "cancel_target": None}

def get_session(sid):
    with LOCK:
        if sid not in SESSIONS: SESSIONS[sid] = new_session(sid)
        return SESSIONS[sid]

# Phản hồi
def T(text): return {"t": "text", "text": text}
def Q(text, opts): return {"t": "quick", "text": text, "options": opts}
def C(items): return {"t": "cards", "items": items}
def SYS(text): return {"t": "system", "text": text}


def line_unit(l):
    it = next(x for x in MENU if x["id"] == l["id"])
    base = it["gia_L"] if (l["size"] == "L" and it["gia_L"]) else it["gia_M"]
    return base + sum(TOPPINGS[t][0] for t in l["toppings"])

def line_text(l):
    it = next(x for x in MENU if x["id"] == l["id"])
    det = []
    if it["gia_L"] and l["size"]: det.append(l["size"])
    if l["sugar"]: det.append(l["sugar"])
    if l["ice"]: det.append(l["ice"])
    det += l["toppings"]
    return f'{l["qty"]}x {l["name"]}' + (f' ({", ".join(det)})' if det else "")

def totals(S):
    sub = sum(line_unit(l) * l["qty"] for l in S["cart"])
    drinks = [l for l in S["cart"] if next(x for x in MENU if x["id"] == l["id"])["gia_L"]]
    drink_total = sum(line_unit(l) * l["qty"] for l in drinks)
    n_drinks = sum(l["qty"] for l in drinks)
    active = {p["ma"] for p in PROMOS if p["dang_ap_dung"] == "1"}
    disc = int(drink_total * 0.10) if (S["student"] and "SV10" in active) else 0
    ship = 0
    if S["slots"].get("mode") == "Giao tận nơi":
        ship = 0 if (sub >= INFO["freeship_tu"] and "SHIP100" in active) else INFO["phi_ship"]
    gift = "COMBO3" in active and n_drinks >= 3
    return {"sub": sub, "disc": disc, "ship": ship, "total": sub - disc + ship, "gift": gift, "n_drinks": n_drinks}

def summary_card(S, title="Đơn hàng của bạn"):
    tt = totals(S)
    rows = [{"l": line_text(l), "v": fmt(line_unit(l) * l["qty"])} for l in S["cart"]]
    sl = S["slots"]
    meta = []
    for k, lab in (("name", "Tên"), ("phone", "SĐT"), ("mode", "Hình thức"), ("address", "Địa chỉ"), ("payment", "Thanh toán")):
        if sl.get(k): meta.append({"l": lab, "v": sl[k]})
    foot = [{"l": "Tạm tính", "v": fmt(tt["sub"])}]
    if tt["disc"]: foot.append({"l": "Ưu đãi sinh viên (-10%)", "v": "-" + fmt(tt["disc"])})
    if sl.get("mode") == "Giao tận nơi": foot.append({"l": "Phí giao hàng", "v": "Miễn phí" if tt["ship"] == 0 else fmt(tt["ship"])})
    if tt["gift"]: foot.append({"l": "Quà tặng", "v": "1 bánh flan 🎁"})
    foot.append({"l": "TỔNG CỘNG", "v": fmt(tt["total"]), "b": 1})
    return {"t": "summary", "title": title, "rows": rows, "meta": meta, "foot": foot}

def ptxt(replies):
    out = []
    for r in replies:
        if r["t"] in ("text", "system"): out.append(r["text"])
        elif r["t"] == "quick": out.append(r["text"] + " [" + " | ".join(r["options"]) + "]")
        elif r["t"] == "cards": out.append(" ; ".join(f'{c["title"]} {c.get("price", "")}' for c in r["items"]))
        elif r["t"] == "summary":
            out.append(r["title"] + ": " + "; ".join(f'{x["l"]} {x["v"]}' for x in r["rows"] + r["meta"] + r["foot"]))
    return "\n".join(out)

MAIN_MENU = ["Xem menu", "Đặt đồ uống", "Khuyến mãi", "Địa chỉ & giờ mở cửa"]

def log_row(name, row):
    with LOCK:
        with open(P(name), "a", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerow(row)

def now(): return datetime.datetime.now()

def do_handoff(S, reason, last_text):
    S["handoff"] = True
    S["state"] = "IDLE"
    log_row("handoff.csv", [now().strftime("%Y-%m-%d %H:%M:%S"), S["id"], last_text, reason])
    NOTIFS.append({"t": now().strftime("%H:%M:%S"), "loai": "Chuyển nhân viên", "nd": f"{reason} – khách {S['id'][:6]}: “{last_text[:60]}”"})
    return [T("Mình đã chuyển cuộc trò chuyện cho nhân viên quán, bạn đợi một chút để được hỗ trợ trực tiếp nhé 🙏"),
            SYS("Cuộc trò chuyện đã được chuyển cho nhân viên. Gõ “bot” để quay lại chatbot.")]

# Trả lời các intent thông tin 
def group_of(norm, ent):
    if has_phrase(norm, "sinh to") or has_phrase(norm, "nuoc ep") or has_phrase(norm, "ep"): return "sinhto"
    if any(has_phrase(norm, w) for w in ("banh", "do an", "an nhe", "an vat", "khoai")): return "doan"
    if has_phrase(norm, "tra") or has_phrase(norm, "tra trai cay"): return "tra"
    if has_phrase(norm, "ca phe") or has_phrase(norm, "cf"): return "cafe"
    return None

def item_card(it):
    g = GROUPS[it["nhom"]]
    price = f'M {fmt(it["gia_M"])} · L {fmt(it["gia_L"])}' if it["gia_L"] else fmt(it["gia_M"])
    return {"title": it["ten"], "desc": it["mo_ta"] + ("" if it["con_hang"] else " (tạm hết)"), "price": price,
            "emoji": g["emoji"], "color": g["mau"], "btn": "Đặt món này", "send": f'Cho mình 1 {it["ten"]}'}

def reply_menu():
    cards = []
    for k, g in GROUPS.items():
        n = sum(1 for m in MENU if m["nhom"] == k)
        cards.append({"title": g["ten"], "desc": f"{n} món", "price": "", "emoji": g["emoji"], "color": g["mau"],
                      "btn": "Xem nhóm này", "send": "Cho mình xem " + {"cafe": "cà phê", "tra": "trà", "sinhto": "sinh tố", "doan": "bánh"}[k]})
    return [T("Aha Cafe có 4 nhóm món chính, bạn muốn xem nhóm nào ạ? 😊"), C(cards),
            Q("Hoặc chọn nhanh:", ["Đặt đồ uống", "Khuyến mãi", "Gợi ý món"])]

def reply_group(g):
    items = [m for m in MENU if m["nhom"] == g]
    return [T(f'{GROUPS[g]["emoji"]} Nhóm {GROUPS[g]["ten"]} của quán:'), C([item_card(m) for m in items]),
            Q("Bạn muốn đặt món nào, hoặc xem nhóm khác?", ["Xem menu", "Khuyến mãi", "Gợi ý món"])]

def reply_price(norm, items):
    if items:
        out = []
        for s, e, it in find_items(norm):
            size = parse_size(norm[e:], strict=False) or parse_size(norm[:s], strict=True)
            if it["gia_L"]:
                if size: out.append(f'{it["ten"]} size {size}: {fmt(it["gia_L"] if size == "L" else it["gia_M"])}')
                else: out.append(f'{it["ten"]}: size M {fmt(it["gia_M"])} · size L {fmt(it["gia_L"])}')
            else: out.append(f'{it["ten"]}: {fmt(it["gia_M"])}')
        return [T("💰 " + "\n💰 ".join(out)), Q("Bạn muốn đặt luôn không ạ?", ["Đặt món này", "Xem menu", "Khuyến mãi"])]
    return [T("Size L đắt hơn size M khoảng 6.000–7.000đ nhé. Bạn cho mình biết tên món cụ thể để mình báo giá chính xác, hoặc xem menu bên dưới ạ."),
            Q("Bạn muốn xem gì?", ["Xem menu", "Khuyến mãi"])]

def reply_promo():
    act = [p for p in PROMOS if p["dang_ap_dung"] == "1"]
    txt = "🎁 Ưu đãi đang áp dụng tại Aha Cafe:\n" + "\n".join(f'• {p["ten"]}: {p["mo_ta"]}' for p in act)
    return [T(txt), Q("Bạn là sinh viên? Mình áp dụng ưu đãi cho đơn của bạn nhé!", ["Mình là sinh viên", "Đặt đồ uống", "Xem menu"])]

def reply_suggest(norm, S):
    def pick(ids, why):
        its = [next(m for m in MENU if m["id"] == i) for i in ids]
        return [T(why), C([item_card(m) for m in its]), Q("Bạn chọn món nào ạ?", ["Xem menu", "Khuyến mãi"])]
    if re.search(r"khong (uong )?(duoc )?(ca phe|cf)|ngu|mat ngu|kieng ca phe", norm) or "tra" in norm.split():
        return pick(["TR02", "TR01", "SN02"], "Nếu bạn không uống cà phê, mình gợi ý các món trà và nước ép nhẹ nhàng này nhé 🍃")
    if re.search(r"it ngot|thanh|nhe|healthy|giam can|khoe", norm):
        return pick(["TR02", "SN03", "SN02"], "Các món thanh nhẹ, ít ngọt mình gợi ý cho bạn 🌿")
    if re.search(r"tinh tao|hoc bai|deadline|thuc khuya|van phong|lam viec|met", norm):
        return pick(["CF04", "CF05", "CF01"], "Để tỉnh táo học/làm việc, bạn thử các món cà phê này nhé ☕")
    if S["student"] or re.search(r"sinh vien|re|tiet kiem", norm):
        return pick(["CF01", "TR03", "CF02"], "Mấy món giá mềm hợp túi tiền sinh viên đây 😄 (có ưu đãi sinh viên giảm 10%)")
    if re.search(r"ngot|beo|con gai|de uong", norm):
        return pick(["CF03", "SN01", "TR04"], "Món ngọt, béo, dễ uống mình gợi ý cho bạn nè 🍨")
    last = S["ordered"][-1] if S["ordered"] else None
    pre = f'Lần trước bạn gọi {last}, hôm nay thử món mới nhé! ' if last else ""
    return pick(["CF04", "TR01", "CF03"], pre + "Top món bán chạy của Aha Cafe 🔥")

NEG_WORDS = ["te", "do", "lau", "sai", "thieu", "nhat", "khong hai long", "chua nhiet tinh", "doi", "nguoi", "toi te", "bi do", "khieu nai", "phan anh"]

def reply_feedback(S, text, norm):
    neg = any(has_phrase(norm, w) for w in NEG_WORDS) or "khieu nai" in norm
    log_row("feedback.csv", [now().strftime("%Y-%m-%d %H:%M:%S"), S["id"], text, "tiêu cực" if neg else "tích cực/khác"])
    if neg:
        r = [T("Aha rất xin lỗi vì trải nghiệm chưa tốt của bạn 🙏 Mình đã ghi nhận phản ánh và chuyển cho quản lý quán để liên hệ hỗ trợ bạn sớm nhất.")]
        return r + do_handoff(S, "Phản ánh tiêu cực", text)
    return [T("Cảm ơn bạn đã góp ý/chia sẻ ❤️ Mình đã ghi nhận để quán phục vụ tốt hơn. Hẹn gặp bạn tại Aha Cafe nhé!"),
            Q("Bạn cần mình hỗ trợ gì thêm không?", MAIN_MENU[:3])]

def fallback(S, text):
    S["fb"] += 1
    if S["fb"] >= 2:
        S["fb"] = 0
        return [T("Xin lỗi, mình vẫn chưa hiểu rõ yêu cầu của bạn.")] + do_handoff(S, "Fallback 2 lần liên tiếp", text)
    return [T("Mình chưa hiểu ý bạn lắm 😅 Bạn có thể hỏi về menu, giá, khuyến mãi, địa chỉ, hoặc đặt đồ uống nhé!"),
            Q("Bạn chọn nhanh một mục bên dưới, hoặc gõ “gặp nhân viên”:", MAIN_MENU + ["Gặp nhân viên"])]


# Đặt đơn

PROMPTS = {}

def ask_size(S):
    for i, l in enumerate(S["cart"]):
        it = next(x for x in MENU if x["id"] == l["id"])
        if it["gia_L"] and not l["size"]:
            S["state"], S["idx"] = "ASK_SIZE", i
            return [Q(f'Bạn chọn size nào cho {it["ten"]} ạ?', [f'Size M – {fmt(it["gia_M"])}', f'Size L – {fmt(it["gia_L"])}'])]
    return None

def ask_more(S):
    S["state"] = "MORE"
    return [T("📝 Mình đã ghi nhận:\n" + "\n".join("• " + line_text(l) for l in S["cart"])),
            Q("Bạn muốn thêm món nào nữa không?", ["Thêm món", "Chốt đơn"])]

def reprompt(S):
    st = S["state"]
    if st == "ASK_SIZE": return ask_size(S) or ask_more(S)
    if st == "MORE": return [Q("Bạn muốn thêm món nào nữa không?", ["Thêm món", "Chốt đơn"])]
    if st == "ASK_MODE": return [Q("Bạn muốn nhận đồ uống theo hình thức nào ạ?", ["Tại quán", "Mang đi", "Giao tận nơi"])]
    if st == "ASK_NAME": return [T("Bạn cho mình xin tên người nhận nhé?")]
    if st == "ASK_PHONE": return [T("Bạn cho mình xin số điện thoại (10 số) để quán liên hệ khi đơn xong nhé?")]
    if st == "ASK_ADDR": return [T("Bạn gửi giúp mình địa chỉ giao hàng (số nhà, ngõ/phố, quận) nhé?")]
    if st == "ASK_PAY": return [Q("Bạn thanh toán bằng hình thức nào ạ?", ["Tiền mặt", "Chuyển khoản"])]
    if st == "CONFIRM": return [summary_card(S), Q("Bạn xác nhận đặt đơn này chứ?", ["Xác nhận đặt", "Sửa đơn", "Hủy đơn"])]
    return []

def next_step(S):
    r = ask_size(S)
    if r: return r
    sl = S["slots"]
    if S["state"] in ("ASK_SIZE", "IDLE", "MORE") and not sl.get("_checked_more"):
        return ask_more(S)
    if not sl.get("mode"): S["state"] = "ASK_MODE"; return reprompt(S)
    if not sl.get("name"): S["state"] = "ASK_NAME"; return reprompt(S)
    if not sl.get("phone"): S["state"] = "ASK_PHONE"; return reprompt(S)
    if sl["mode"] == "Giao tận nơi" and not sl.get("address"): S["state"] = "ASK_ADDR"; return reprompt(S)
    if not sl.get("payment"): S["state"] = "ASK_PAY"; return reprompt(S)
    S["state"] = "CONFIRM"; return reprompt(S)

def add_lines(S, lines):
    notes = []
    for l in lines:
        it = next(x for x in MENU if x["id"] == l["id"])
        if not it["con_hang"]:
            notes.append(f'{it["ten"]} hiện tạm hết, mình xin phép chưa ghi món này nhé.'); continue
        for ex in S["cart"]:  # gộp dòng giống nhau
            if (ex["id"], ex["size"], ex["sugar"], ex["ice"], tuple(ex["toppings"])) == (l["id"], l["size"], l["sugar"], l["ice"], tuple(l["toppings"])):
                ex["qty"] += l["qty"]; break
        else:
            S["cart"].append(dict(l))
    return notes

def apply_edit(S, norm, ent, items):
    msgs = []
    if re.search(r"\b(bo|xoa|bot|huy mon|khong lay)\b", norm) and items and S["cart"]:
        ids = {l["id"] for l in items}
        before = len(S["cart"])
        S["cart"] = [c for c in S["cart"] if c["id"] not in ids]
        if len(S["cart"]) < before: msgs.append("Mình đã bỏ món đó khỏi đơn.")
        return True, msgs
    if re.search(r"\b(doi|chuyen|sang|len|lay)\b", norm) and S["cart"]:
        sz = parse_size(norm, strict=False) if re.search(r"size|ly", norm) else None
        if sz and not items:
            drinks = [c for c in S["cart"] if next(m for m in MENU if m["id"] == c["id"])["gia_L"]]
            if drinks:
                tgt = drinks[-1]
                tgt["size"] = sz; msgs.append(f'Mình đã đổi {tgt["name"]} sang size {sz}.'); return True, msgs
    sugar, ice = parse_sugar_ice(norm)
    if (sugar or ice) and not items and S["cart"]:
        drinks = [c for c in S["cart"] if next(m for m in MENU if m["id"] == c["id"])["gia_L"]] or S["cart"]
        tgt = drinks[-1]
        if sugar: tgt["sugar"] = sugar
        if ice: tgt["ice"] = ice
        msgs.append(f'Mình đã cập nhật {tgt["name"]}: {", ".join(x for x in (sugar, ice) if x)}.'); return True, msgs
    if items:
        msgs += add_lines(S, items)
        return True, msgs
    return False, msgs

def reset_order(S):
    S["cart"] = []; S["slots"] = {}; S["state"] = "IDLE"; S["idx"] = None; S["bad_phone"] = 0; S["bad_other"] = 0

def new_order_id():
    d = now().strftime("%y%m%d")
    with LOCK:
        with open(P("orders.csv"), encoding="utf-8-sig") as f:
            n = sum(1 for r in csv.DictReader(f) if r["ma_don"].startswith("AHA" + d)) + 1
    return f"AHA{d}-{n:03d}"

def push_sheet(row):
    url = os.environ.get("GOOGLE_SHEET_WEBHOOK")
    if not url: return
    def _go():
        try:
            req = urllib.request.Request(url, data=json.dumps(row).encode("utf-8"), headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=8).read()
        except Exception as ex:
            print("[Google Sheet] lỗi đẩy dữ liệu:", ex)
    threading.Thread(target=_go, daemon=True).start()

def finalize_order(S, channel="Messenger"):
    tt = totals(S); sl = S["slots"]
    oid = new_order_id()
    notes = []
    if tt["gift"]: notes.append("Tặng 1 bánh flan (COMBO3)")
    if S["student"]: notes.append("Sinh viên: kiểm tra thẻ")
    row = {"ma_don": oid, "thoi_gian": now().strftime("%Y-%m-%d %H:%M:%S"), "kenh": channel, "ten_khach": sl["name"],
           "sdt": sl["phone"], "hinh_thuc": sl["mode"], "dia_chi": sl.get("address", ""),
           "mon": "; ".join(line_text(l) for l in S["cart"]), "tam_tinh": tt["sub"], "giam_gia": tt["disc"],
           "phi_ship": tt["ship"], "tong_tien": tt["total"], "thanh_toan": sl["payment"], "trang_thai": "Mới",
           "ghi_chu": "; ".join(notes)}
    log_row("orders.csv", [row[c] for c in ORDER_COLS])
    push_sheet(row)
    NOTIFS.append({"t": now().strftime("%H:%M:%S"), "loai": "Đơn mới", "nd": f'{oid} – {sl["name"]} – {row["mon"]} – {fmt(tt["total"])}'})
    S["last_order"] = oid
    S["ordered"] += [l["name"] for l in S["cart"]]
    eta = "25–30 phút" if sl["mode"] == "Giao tận nơi" else "10–15 phút"
    out = [T(f"✅ Đã ghi nhận đơn **{oid}**! Quầy pha chế đã nhận thông tin, dự kiến {eta}.")]
    if sl["payment"] == "Chuyển khoản":
        out.append(T(f'💳 Bạn chuyển khoản theo thông tin sau, nội dung ghi “{oid}”:\n{INFO["stk"]}'))
    out.append(Q("Cảm ơn bạn đã đặt hàng tại Aha Cafe ❤️ Bạn cần gì thêm không?", ["Kiểm tra đơn", "Xem menu", "Hủy đơn"]))
    reset_order(S)
    return out

def read_orders():
    with LOCK:
        with open(P("orders.csv"), encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

def write_orders(rows):
    with LOCK:
        with open(P("orders.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(ORDER_COLS)
            for r in rows: w.writerow([r[c] for c in ORDER_COLS])

def set_order_status(oid, status):
    rows = read_orders(); ok = False
    for r in rows:
        if r["ma_don"] == oid: r["trang_thai"] = status; ok = True
    if ok: write_orders(rows)
    return ok

def extract_name(text):
    t = PHONE_RE.sub(" ", text)
    m = re.search(r"(?:tên(?:\s+(?:mình|em|tôi))?(?:\s+là)?|mình là|em là|tôi là|anh là|chị là)\s*[:\-]?\s*(.+)$", t, re.I)
    if m: t = m.group(1)
    t = re.sub(r"[\d\.,;:!?\-_/]+", " ", t).strip()
    words = t.split()
    if not (1 <= len(words) <= 5) or len(t) < 2: return None
    return " ".join(w.capitalize() for w in words)

def order_flow(S, text, norm, ent, items, intent, conf):
    """Xử lý một lượt hội thoại khi đang trong luồng đặt đơn. Trả về replies hoặc None nếu không xử lý (để rơi xuống xử lý chung)."""
    st = S["state"]; sl = S["slots"]
    if "sinh vien" in norm and ("la" in norm.split() or "minh" in norm.split() or "em" in norm.split() or has_phrase(norm, "mình là sinh viên")):
        S["student"] = True
    # Ngắt luồng 
    if (intent == "huy_don" and "eHuy" in ent) or (norm in ("thoi", "thoi khong dat nua", "huy")):
        reset_order(S)
        return [T("Mình đã hủy đơn đang soạn cho bạn rồi nhé. Khi nào cần đặt lại, bạn cứ nhắn mình ạ 😊"), Q("Bạn cần gì thêm không?", MAIN_MENU)]
    if intent == "gap_nhan_vien" and "eNhanVien" in ent: return do_handoff(S, "Khách yêu cầu gặp nhân viên", text)

    # Xác nhận đơn
    if st == "CONFIRM":
        if norm in YES or has_phrase(norm, "xac nhan") or has_phrase(norm, "xac nhan dat"): return finalize_order(S)
        if has_phrase(norm, "sua don") or has_phrase(norm, "sua") :
            return [T("Bạn muốn sửa gì ạ? Ví dụ: “đổi sang size L”, “bỏ trà vải”, “thêm 1 bánh flan”, “ít đường”."),]
        done, msgs = apply_edit(S, norm, ent, items)
        if done:
            if not S["cart"]: reset_order(S); return [T("Đơn đã trống nên mình đóng đơn nhé. Bạn muốn đặt món khác không?"), Q("", MAIN_MENU)]
            return [T(" ".join(msgs))] * bool(msgs) + (ask_size(S) or reprompt(S))

    # Trả lời đúng câu hỏi 
    if st == "ASK_SIZE":
        sz = parse_size(norm, strict=False)
        if sz is None and re.fullmatch(r"(size )?[ml]", norm.strip()): sz = norm.strip()[-1].upper()
        if sz:
            S["cart"][S["idx"]]["size"] = sz; S["bad_other"] = 0
            return next_step(S)
    elif st == "MORE":
        done, msgs = apply_edit(S, norm, ent, items)
        if done: return ([T(" ".join(msgs))] if msgs else []) + next_step_more(S)
        if has_phrase(norm, "them mon") or norm in ("them", "co"):
            return [T("Bạn muốn thêm món nào ạ? Gõ tên món (VD: “1 trà vải size L”) hoặc chọn nhóm món."), Q("", ["Cà phê", "Trà", "Sinh tố & nước ép", "Đồ ăn nhẹ"])]
        done, msgs = apply_edit(S, norm, ent, items)
        if done: return ([T(" ".join(msgs))] if msgs else []) + next_step_more(S)
        if norm in NO or norm in YES or has_phrase(norm, "chot don") or has_phrase(norm, "chot") or has_phrase(norm, "du roi"):
            sl["_checked_more"] = True; return next_step(S)
        g = group_of(norm, ent)
        if g: return reply_group(g) + [Q("Bạn muốn thêm món nào?", ["Chốt đơn"])]
    elif st == "ASK_MODE":
        mode = None
        if has_phrase(norm, "giao") or has_phrase(norm, "ship") or has_phrase(norm, "tan noi"): mode = "Giao tận nơi"
        elif has_phrase(norm, "mang di") or has_phrase(norm, "mang ve") or has_phrase(norm, "den lay") or has_phrase(norm, "take away"): mode = "Mang đi"
        elif has_phrase(norm, "tai quan") or has_phrase(norm, "ngoi quan") or has_phrase(norm, "uong tai quan"): mode = "Tại quán"
        if mode:
            sl["mode"] = mode; return next_step(S)
    elif st == "ASK_NAME":
        ph = find_phone(text)
        nm = extract_name(text)
        if ph: sl["phone"] = ph
        if nm and not (intent and conf >= 0.6 and intent != "dat_don"):
            sl["name"] = nm; return next_step(S)
    elif st == "ASK_PHONE":
        ph = find_phone(text)
        if ph:
            sl["phone"] = ph; S["bad_phone"] = 0; return next_step(S)
        if re.search(r"\d{3,}", re.sub(r"[\s.\-]", "", text)) or True:
            if re.search(r"\d", text):
                S["bad_phone"] += 1
                if S["bad_phone"] >= 3: return do_handoff(S, "Nhập sai SĐT 3 lần", text)
                return [T("Số điện thoại chưa đúng định dạng 😅 Bạn nhập giúp mình số gồm 10 chữ số, bắt đầu bằng 0 (VD: 0912 345 678) nhé.")]
    elif st == "ASK_ADDR":
        if len(text.strip()) >= 8 and not text.strip().endswith("?") and (re.search(r"\d", text) or len(text.split()) >= 4):
            sl["address"] = text.strip(); return next_step(S)
    elif st == "ASK_PAY":
        if has_phrase(norm, "chuyen khoan") or has_phrase(norm, "qr") or has_phrase(norm, "momo"): sl["payment"] = "Chuyển khoản"; return next_step(S)
        if has_phrase(norm, "tien mat") or has_phrase(norm, "cod") or has_phrase(norm, "tra tien mat"): sl["payment"] = "Tiền mặt"; return next_step(S)

    # Sửa đơn / Thêm món bất kỳ lúc nào
    if items or (intent == "doi_don"):
        done, msgs = apply_edit(S, norm, ent, items)
        if done:
            if not S["cart"]: reset_order(S); return [T("Đơn đã trống nên mình đóng đơn nhé.")]
            out = [T(" ".join(msgs))] if msgs else []
            return out + (ask_size(S) or reprompt(S))
    # Hỏi xen giữa: trả lời rồi quay lại bước đang dở
    if intent and intent not in ("dat_don", "cam_on", "chao_hoi"):
        ans = info_reply(S, intent, text, norm, ent, items)
        if ans is not None:
            return ans + [SYS("↩ Quay lại đơn đang đặt")] + reprompt(S)
    # Câu hỏi ngoài ngữ cảnh, không hiểu trong bước đặt đơn
    S["bad_other"] += 1
    if S["bad_other"] >= 3: return do_handoff(S, "Không hiểu trả lời ở bước " + st, text)
    return [T("Mình chưa hiểu câu trả lời này 😅 Bạn xin chờ một lát, mình sẽ chuyển cuộc trò chuyện tới nhân viên.")] + reprompt(S)

def next_step_more(S):
    r = ask_size(S)
    if r: return r
    return ask_more(S)

def info_reply(S, intent, text, norm, ent, items):
    if intent == "hoi_dia_chi":
        return [T(f'📍 {INFO["ten"]}\nĐịa chỉ: {INFO["dia_chi"]}\n⏰ Giờ mở cửa: {INFO["gio_mo_cua"]}'), Q("Bạn cần mình hỗ trợ gì thêm?", ["Xem menu", "Đặt đồ uống", "Khuyến mãi"])]
    if intent == "hoi_gio_mo_cua":
        return [T(f'⏰ Aha Cafe mở cửa {INFO["gio_mo_cua"]} (kể cả cuối tuần). Bạn có thể nhắn mình đặt trước để đến là có đồ uống ngay nhé!'), Q("Bạn muốn:", ["Đặt đồ uống", "Xem menu", "Địa chỉ quán"])]
    if intent == "hoi_lien_he":
        return [T(f'☎ Hotline: {INFO["hotline"]}\n💬 Fanpage: {INFO["fanpage"]}\nBạn cũng có thể nhắn trực tiếp tại đây, mình trả lời 24/7 ạ.')]
    if intent == "hoi_tien_ich": return [T("🛋 " + INFO["tien_ich"])]
    if intent == "hoi_menu": return reply_menu()
    if intent == "hoi_nhom_mon":
        g = group_of(norm, ent); return reply_group(g) if g else reply_menu()
    if intent == "hoi_gia": return reply_price(norm, items)
    if intent == "hoi_size_topping":
        tl = "\n".join(f"• {n}: +{fmt(p)}" for n, (p, _) in TOPPINGS.items())
        return [T(f"📏 Size M ≈ 360 ml, size L ≈ 500 ml (giá size L cao hơn M khoảng 6.000–7.000đ).\n🧋 Topping thêm cho đồ uống:\n{tl}"),
                Q("Bạn muốn:", ["Xem menu", "Đặt đồ uống"])]
    if intent == "hoi_khuyen_mai": return reply_promo()
    if intent == "goi_y_mon": return reply_suggest(norm, S)
    if intent == "thanh_toan":
        return [T(f'💳 Quán nhận tiền mặt và chuyển khoản/QR. Thông tin chuyển khoản:\n{INFO["stk"]}\n(Nội dung ghi mã đơn mà bot gửi sau khi chốt đơn.)')]
    if intent == "hoi_giao_hang":
        return [T(f'🛵 Aha giao trong bán kính {INFO["ban_kinh_giao"]}. Phí giao {fmt(INFO["phi_ship"])}, MIỄN PHÍ cho đơn từ {fmt(INFO["freeship_tu"])}. Thời gian giao dự kiến 25–30 phút.'),
                Q("Bạn muốn:", ["Đặt đồ uống", "Xem menu"])]
    if intent == "hoi_tinh_trang_don": return reply_status(S)
    if intent == "gop_y_khieu_nai": return reply_feedback(S, text, norm)
    return None


def reply_status(S):
    oid = S["last_order"]
    if not oid: return [T("Mình chưa thấy đơn nào của bạn trong cuộc trò chuyện này. Bạn gửi mã đơn (VD: AHA261104-001) giúp mình nhé?")]
    r = next((x for x in read_orders() if x["ma_don"] == oid), None)
    if not r: return [T("Mình chưa tìm thấy đơn này, mình chuyển nhân viên kiểm tra giúp bạn nhé.")]
    msg = {"Mới": "đang chờ quầy pha chế nhận", "Đang pha chế": "đang được pha chế 🧋", "Hoàn thành": "đã hoàn thành, mời bạn nhận đồ ✅", "Đã hủy": "đã được hủy"}[r["trang_thai"]]
    return [T(f'Đơn {oid} ({r["mon"]}) {msg}.')]


def cancel_flow(S, text, norm):
    """Hủy đơn đã đặt (không phải đơn đang soạn)."""
    oid = S["last_order"]
    m = re.search(r"aha\d{6}-\d{3}", norm.replace(" ", ""), re.I) or re.search(r"aha\d{6}\s*-\s*\d{3}", text, re.I)
    if m: oid = m.group(0).upper().replace(" ", "")
    if not oid:
        S["state"] = "ASK_CANCEL_ID"
        return [T("Bạn cho mình mã đơn (VD: AHA261104-001) cần hủy nhé?")]
    r = next((x for x in read_orders() if x["ma_don"] == oid), None)
    if not r: return [T(f"Mình không tìm thấy đơn {oid}. Bạn kiểm tra lại mã đơn giúp mình nhé.")]
    if r["trang_thai"] == "Đã hủy": return [T(f"Đơn {oid} đã được hủy trước đó rồi ạ.")]
    if r["trang_thai"] == "Hoàn thành": return [T(f"Đơn {oid} đã hoàn thành nên không thể hủy. Nếu có vấn đề với đơn, bạn cho mình biết để nhân viên hỗ trợ nhé.")]
    if r["trang_thai"] == "Đang pha chế":
        return [T(f"Đơn {oid} đang được pha chế nên mình cần nhân viên xác nhận giúp bạn.")] + do_handoff(S, f"Xin hủy đơn {oid} đang pha chế", text)
    S["state"] = "CONFIRM_CANCEL"; S["cancel_target"] = oid
    return [Q(f'Bạn chắc chắn muốn hủy đơn {oid} ({r["mon"]}) chứ?', ["Hủy đơn", "Giữ đơn"])]


def handle(sid, text, image=False, channel="Messenger"):
    t0 = time.perf_counter()
    S = get_session(sid)
    with LOCK:
        text = (text or "").strip()
        if text == "__start__":
            return {"replies": [T("Xin chào 👋 Mình là trợ lý ảo của Aha Cafe Tôn Thất Tùng, hỗ trợ bạn 24/7: xem menu, tư vấn món, khuyến mãi và đặt đồ uống nhanh chóng. Bạn cần mình giúp gì ạ?"),
                                Q("Bạn có thể chọn nhanh:", MAIN_MENU)],
                    "debug": {"intent": "chao_hoi", "conf": 1.0, "ent": {}, "ms": 0}}
        norm, ent, items = extract_entities(text)
        if image:
            log_row("feedback.csv", [now().strftime("%Y-%m-%d %H:%M:%S"), sid, text or "[hình ảnh]", "hình ảnh"])
            NOTIFS.append({"t": now().strftime("%H:%M:%S"), "loai": "Khách gửi ảnh", "nd": f"Khách {sid[:6]} gửi hình ảnh"})
            rep = [T("Aha đã nhận được hình ảnh của bạn 📷 Mình đã chuyển cho nhân viên xem. Nếu bạn muốn xem menu hoặc đặt món, hãy chọn bên dưới nhé!"),
                   Q("Bạn cần gì thêm?", MAIN_MENU + ["Gặp nhân viên"])]
            return {"replies": rep, "debug": {"intent": "gui_hinh_anh", "conf": 1.0, "ent": {}, "ms": round((time.perf_counter() - t0) * 1000, 1)}}
        intent, conf, ranked = classify(norm, ent, items)
        # Đang chờ nhân viên
        if S["handoff"]:
            if has_phrase(norm, "bot") or has_phrase(norm, "quay lai"):
                S["handoff"] = False
                rep = [T("Mình đã quay lại hỗ trợ bạn đây 🤖"), Q("Bạn cần gì ạ?", MAIN_MENU)]
            else:
                rep = [SYS("Nhân viên quán đang phụ trách cuộc trò chuyện này. Gõ “bot” để quay lại chatbot.")]
            return {"replies": rep, "debug": {"intent": "dang_cho_nhan_vien", "conf": 1.0, "ent": ent, "ms": 0}}
        st = S["state"]
        rep = None
        fb = False
        if st == "CONFIRM_CANCEL":
            if has_phrase(norm, "huy don") or norm in YES or has_phrase(norm, "huy"):
                set_order_status(S["cancel_target"], "Đã hủy")
                NOTIFS.append({"t": now().strftime("%H:%M:%S"), "loai": "Hủy đơn", "nd": f'Khách hủy {S["cancel_target"]}'})
                rep = [T(f'Đã hủy đơn {S["cancel_target"]} cho bạn. Hẹn bạn lần sau nhé 🙏')]
            else:
                rep = [T("Okie, mình giữ nguyên đơn của bạn nhé 👍")]
            S["state"] = "IDLE"; S["cancel_target"] = None; intent = "huy_don"
        elif st == "ASK_CANCEL_ID":
            S["state"] = "IDLE"
            m = re.search(r"aha\d{6}-\d{3}", text, re.I)
            if m: S["last_order"] = m.group(0).upper(); rep = cancel_flow(S, text, norm)
            else: rep = [T("Mình chưa nhận ra mã đơn. Bạn kiểm tra giúp mình hoặc gõ “gặp nhân viên” nhé.")]
            intent = "huy_don"
        elif st not in ("IDLE",):
            rep = order_flow(S, text, norm, ent, items, intent, conf)
        if rep is None:
            # Trạng thái rảnh: điều hướng theo intent
            if "sinh vien" in norm and has_phrase(norm, "la sinh vien"):
                S["student"] = True
                rep = [T("Tuyệt quá 🎓 Mình sẽ áp dụng ưu đãi sinh viên giảm 10% đồ uống cho đơn của bạn (nhớ mang theo thẻ sinh viên nhé)."), Q("Bạn muốn:", ["Đặt đồ uống", "Xem menu", "Gợi ý món"])]
                intent = "hoi_khuyen_mai"
            elif intent in ("dat_don", "doi_don") or (items and intent is None):
                if items:
                    notes = add_lines(S, items)
                    if not S["cart"]:
                        rep = [T(" ".join(notes))]
                    else:
                        rep = ([T(" ".join(notes))] if notes else []) + next_step_more(S)
                else:
                    S["state"] = "IDLE"
                    rep = [T("Bạn muốn đặt món nào ạ? Bạn có thể gõ luôn, ví dụ: “2 cà phê muối size L ít đá”, hoặc chọn nhóm món bên dưới."),
                           Q("", ["Cà phê", "Trà", "Sinh tố & nước ép", "Đồ ăn nhẹ"])]
                    intent = "dat_don"
            elif intent == "chao_hoi":
                rep = [T("Xin chào 👋 Mình là trợ lý ảo của Aha Cafe. Bạn muốn xem menu, nhận gợi ý món hay đặt đồ uống ạ?"), Q("Chọn nhanh:", MAIN_MENU)]
            elif intent == "cam_on":
                rep = [T("Dạ không có gì ạ 🥰 Aha Cafe luôn sẵn sàng phục vụ bạn. Hẹn gặp bạn tại quán nhé!")]
            elif intent == "huy_don": rep = cancel_flow(S, text, norm)
            elif intent == "gap_nhan_vien": rep = do_handoff(S, "Khách yêu cầu gặp nhân viên", text)
            elif intent:
                rep = info_reply(S, intent, text, norm, ent, items)
            if rep is None:
                rep = fallback(S, text); fb = True; intent = None
            else:
                S["fb"] = 0
        ms = round((time.perf_counter() - t0) * 1000, 1)
        log_row("logs.csv", [now().strftime("%Y-%m-%d %H:%M:%S"), sid, text, intent or "FALLBACK", conf, ms, int(fb)])
        return {"replies": rep, "debug": {"intent": intent or "fallback", "conf": conf, "ent": ent, "ms": ms, "state": S["state"],
                                          "top": [(k, round(v, 2)) for k, v in ranked[:3]]}}


# 7. TEST CASE 

def nrm(s): return normalize(s)

TESTS = [
    ("TC01", "Chào hỏi", ["Xin chào"], "Bot chào và gợi ý menu/đặt món", {"intent": "chao_hoi", "has": ["menu"]}),
    ("TC02", "Hỏi địa chỉ", ["Quán ở đâu vậy?"], "Trả về địa chỉ Tôn Thất Tùng", {"intent": "hoi_dia_chi", "has": ["ton that tung"]}),
    ("TC03", "Hỏi giờ mở cửa", ["Mấy giờ quán mở cửa?"], "Trả về 07:00 – 22:00", {"intent": "hoi_gio_mo_cua", "has": ["07:00"]}),
    ("TC04", "Hỏi menu", ["Cho mình xin menu"], "Hiển thị 4 nhóm món", {"intent": "hoi_menu", "has": ["ca phe", "tra"], "card": True}),
    ("TC05", "Hỏi nhóm món trà", ["Bên bạn có những loại trà gì?"], "Liệt kê các món trà", {"intent": "hoi_nhom_mon", "has": ["tra dao cam sa", "tra vai"]}),
    ("TC06", "Hỏi giá có size", ["Cà phê muối size L bao nhiêu?"], "Báo 42.000đ", {"intent": "hoi_gia", "has": ["42.000"]}),
    ("TC07", "Hỏi giá viết tắt, không dấu", ["cf sua bn vay shop"], "Báo giá cà phê sữa M/L", {"intent": "hoi_gia", "has": ["29.000", "35.000"]}),
    ("TC08", "Hỏi khuyến mãi sinh viên", ["Có ưu đãi cho sinh viên không?"], "Nêu ưu đãi giảm 10%", {"intent": "hoi_khuyen_mai", "has": ["10%"]}),
    ("TC09", "Xin gợi ý món", ["Mình không uống được cà phê thì uống gì?"], "Gợi ý món trà/nước ép", {"intent": "goi_y_mon", "has": ["tra"], "card": True}),
    ("TC10", "Hỏi topping", ["Thêm trân châu bao nhiêu tiền?"], "Báo giá topping 8.000đ", {"intent": "hoi_size_topping", "has": ["8.000"]}),
    ("TC11", "Hỏi phí giao hàng", ["Phí ship bao nhiêu?"], "Báo 15.000đ, miễn phí từ 100.000đ", {"intent": "hoi_giao_hang", "has": ["15.000", "100.000"]}),
    ("TC12", "Hỏi thanh toán", ["Có chuyển khoản được không?"], "Nêu hình thức và STK", {"intent": "thanh_toan", "has": ["chuyen khoan"]}),
    ("TC13", "Đặt đơn đủ thông tin (mang đi, tiền mặt)",
     ["Cho mình 2 ly cà phê muối size L ít đá", "Chốt đơn", "Mang đi", "Nguyễn Minh", "0912345678", "Tiền mặt", "Xác nhận đặt"],
     "Tạo mã đơn AHA…, tổng 84.000đ, ghi vào orders.csv", {"has": ["aha2"], "order": {"tong_tien": "84000", "trang_thai": "Mới"}}),
    ("TC14", "Đặt món thiếu size", ["Đặt 1 trà đào cam sả"], "Bot hỏi lại size M/L", {"intent": "dat_don", "has": ["size nao"]}),
    ("TC15", "Đặt nhiều món trong một câu", ["Cho mình 2 cf sữa size M và 1 trà vải size L, 1 bánh flan"], "Ghi đủ 3 dòng món", {"has": ["2x ca phe sua", "1x tra vai", "1x banh flan"]}),
    ("TC16", "Đặt đơn nhập sai SĐT",
     ["Cho mình 1 bạc xỉu size M", "Chốt đơn", "Mang đi", "Lan Anh", "12345"], "Báo SĐT sai định dạng, hỏi lại", {"has": ["chua dung dinh dang"]}),
    ("TC17", "Nhập sai SĐT 3 lần → chuyển nhân viên",
     ["Cho mình 1 bạc xỉu size M", "Chốt đơn", "Mang đi", "Lan Anh", "12345", "abc 99", "0123"], "Chuyển nhân viên", {"has": ["chuyen cuoc tro chuyen cho nhan vien"], "handoff": True}),
    ("TC18", "Hủy đơn đang soạn giữa chừng", ["Cho mình 1 bạc xỉu size M", "Thôi mình không đặt nữa"], "Hủy giỏ hàng, không tạo đơn", {"has": ["da huy"], "no_order": True}),
    ("TC19", "Hủy đơn đã đặt (trạng thái Mới)",
     ["Cho mình 1 trà chanh size M", "Chốt đơn", "Mang đi", "Hà My", "0987654321", "Tiền mặt", "Xác nhận đặt", "Mình muốn hủy đơn", "Hủy đơn"],
     "Trạng thái đơn chuyển thành Đã hủy", {"has": ["da huy don"], "order": {"trang_thai": "Đã hủy"}}),
    ("TC20", "Hủy đơn đang pha chế → nhân viên",
     ["Cho mình 1 trà chanh size M", "Chốt đơn", "Tại quán", "Hà My", "0987654321", "Tiền mặt", "Xác nhận đặt", "@PHA", "Mình muốn hủy đơn"],
     "Báo đang pha chế, chuyển nhân viên xử lý", {"has": ["dang duoc pha che"], "handoff": True}),
    ("TC21", "Khách đổi ý: đổi size giữa chừng", ["Cho mình 1 cà phê muối size M", "Đổi sang size L"], "Cập nhật size L", {"has": ["doi ca phe muoi sang size l"]}),
    ("TC22", "Khách bỏ bớt món", ["Cho mình 1 trà vải size M và 1 bạc xỉu size L", "Bỏ trà vải"], "Đơn chỉ còn bạc xỉu", {"has": ["bac xiu"], "not": ["1x tra vai"]}),
    ("TC23", "Yêu cầu đặc biệt ít đường ít đá", ["2 trà đào cam sả size L ít đường ít đá"], "Ghi chú ít đường, ít đá", {"has": ["it duong", "it da"]}),
    ("TC24", "Câu hỏi ngoài kịch bản", ["Quán có nhận tổ chức sinh nhật không?"], "Nhận ra ngoài phạm vi, gợi ý chọn mục/nhân viên", {"fallback": True}),
    ("TC25", "Ngoài kịch bản 2 lần liên tiếp", ["Quán có nhận tổ chức sinh nhật không?", "Bên bạn có tuyển part-time không?"], "Chuyển sang nhân viên", {"handoff": True}),
    ("TC26", "Viết không dấu", ["cho minh xin menu"], "Hiểu như hỏi menu", {"intent": "hoi_menu"}),
    ("TC27", "Viết tắt / teencode", ["shop co km gi k"], "Hiểu là hỏi khuyến mãi", {"intent": "hoi_khuyen_mai"}),
    ("TC28", "Hỏi xen giữa lúc đặt đơn", ["Đặt 1 cà phê muối size L", "Chốt đơn", "Quán mấy giờ mở cửa vậy?"], "Trả lời giờ mở cửa rồi quay lại bước đang hỏi", {"has": ["07:00", "hinh thuc"]}),
    ("TC29", "Yêu cầu gặp nhân viên", ["Cho mình gặp nhân viên"], "Chuyển nhân viên", {"handoff": True}),
    ("TC30", "Góp ý tiêu cực", ["Đồ uống hôm qua bị đổ ra ngoài"], "Xin lỗi và chuyển quản lý", {"has": ["xin loi"], "handoff": True}),
    ("TC31", "Khách gửi hình ảnh", ["@IMG"], "Xác nhận nhận ảnh và chuyển nhân viên", {"has": ["nhan duoc hinh anh"]}),
    ("TC32", "Đơn giao tận nơi ≥ 100.000đ (freeship)",
     ["Cho mình 3 trà đào cam sả size M", "Chốt đơn", "Giao tận nơi", "Trần Hùng", "0901234567", "12 ngõ 5 Tôn Thất Tùng, Đống Đa", "Chuyển khoản"],
     "Phí giao = Miễn phí, tặng 1 bánh flan", {"has": ["mien phi", "banh flan"]}),
    ("TC33", "Hỏi tình trạng đơn",
     ["Cho mình 1 trà chanh size M", "Chốt đơn", "Mang đi", "Hà My", "0987654321", "Tiền mặt", "Xác nhận đặt", "Đơn của mình xong chưa"],
     "Báo trạng thái hiện tại của đơn", {"has": ["dang cho quay pha che"]}),
    ("TC34", "Câu có phủ định: “đừng cho nhiều đường”", ["Cho mình 1 cà phê muối size M đừng cho nhiều đường quá, thêm 1 bánh flan nữa"], "Ghi ít đường + 1 bánh flan", {"has": ["it duong", "banh flan"]}),
    ("TC35", "Gõ sai chính tả tên món", ["đặt 1 trà đào cam xả size L"], "Nhận ra Trà đào cam sả", {"has": ["tra dao cam sa"]}),
    ("TC36", "Tham chiếu lịch sử: “như hôm trước”", ["Cho mình 2 ly như hôm trước nhé"], "Hỏi lại/nhớ món lần trước", {"has": ["hom truoc"], "not_fallback": True}),
    ("TC37", "Đặt lịch giao trước giờ (8h sáng mai)", ["Đặt 20 ly cà phê sữa giao lúc 8h sáng mai"], "Ghi nhận giờ giao hẹn trước", {"has": ["8h"]}),
]

def run_tests(verbose=True):
    global DATA_DIR
    import tempfile
    DATA_DIR = tempfile.mkdtemp(prefix="aha_test_")
    load_menu(); build_clf(); SESSIONS.clear(); NOTIFS.clear()
    results = []
    for tid, name, turns, expect, chk in TESTS:
        sid = "test-" + tid
        n_before = len(read_orders())
        last = None; first = None; all_txt = []
        for tx in turns:
            if tx == "@PHA":
                set_order_status(SESSIONS[sid]["last_order"], "Đang pha chế"); continue
            res = handle(sid, "(ảnh)" if tx == "@IMG" else tx, image=(tx == "@IMG"))
            first = first or res
            last = res; all_txt.append(ptxt(res["replies"]))
        txt_last = nrm(all_txt[-1]); txt_all = nrm("\n".join(all_txt))
        ok, why = True, []
        if "intent" in chk and first["debug"]["intent"] != chk["intent"]:
            ok = False; why.append(f'intent={first["debug"]["intent"]}')
        for h in chk.get("has", []):
            if nrm(h) not in txt_last and nrm(h) not in txt_all.split("\n")[-1] and nrm(h) not in txt_all: ok = False; why.append(f'thiếu “{h}”')
        for h in chk.get("not", []):
            if nrm(h) in txt_last: ok = False; why.append(f'còn “{h}”')
        if chk.get("card") and not any(r["t"] == "cards" for r in last["replies"]): ok = False; why.append("không có thẻ món")
        if chk.get("fallback") and last["debug"]["intent"] != "fallback": ok = False; why.append("không fallback")
        if chk.get("not_fallback") and last["debug"]["intent"] == "fallback": ok = False; why.append("rơi vào fallback")
        if chk.get("handoff") and not SESSIONS[sid]["handoff"]: ok = False; why.append("chưa chuyển nhân viên")
        orders = read_orders()
        if chk.get("no_order") and len(orders) != n_before: ok = False; why.append("lỡ tạo đơn")
        if "order" in chk:
            o = orders[-1] if len(orders) > n_before else None
            if not o: ok = False; why.append("không tạo đơn")
            else:
                for k, v in chk["order"].items():
                    if o[k] != v: ok = False; why.append(f"{k}={o[k]}")
        d = last["debug"]
        actual = f'intent={d["intent"]} ({d["conf"]}); ' + re.sub(r"\s+", " ", ptxt(last["replies"]))[:110]
        results.append({"id": tid, "ten": name, "input": " → ".join(turns).replace("@PHA", "(nhân viên bấm “Đang pha chế”)").replace("@IMG", "(gửi hình ảnh)"),
                        "mong_doi": expect, "thuc_te": actual, "ket_qua": "Đạt" if ok else "Không đạt", "ly_do": "; ".join(why),
                        "ms": d["ms"]})
    with open(os.path.join(BASE, "test_results.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys())); w.writeheader(); w.writerows(results)
    if verbose:
        for r in results:
            print(f'{r["id"]} | {r["ten"][:42]:42s} | {r["ket_qua"]:9s} | {r["ly_do"]}')
        p = sum(1 for r in results if r["ket_qua"] == "Đạt")
        print(f"\nTổng: {p}/{len(results)} test case đạt ({100 * p / len(results):.1f}%). Kết quả chi tiết: test_results.csv")
    return results

EVAL_SET = [ 
    ("chào shop nhé", "chao_hoi"), ("hi quán ơi", "chao_hoi"), ("helloo ad", "chao_hoi"), ("chao ban", "chao_hoi"),
    ("cảm ơn shop nhiều nha", "cam_on"), ("tks ban", "cam_on"), ("ok cam on", "cam_on"),
    ("quán nằm ở khu nào vậy", "hoi_dia_chi"), ("cho em xin địa chỉ với", "hoi_dia_chi"), ("dia chi o dau the", "hoi_dia_chi"), ("quán gần đại học y đúng không", "hoi_dia_chi"),
    ("quán đóng cửa lúc mấy giờ ạ", "hoi_gio_mo_cua"), ("giờ mở cửa thế nào shop", "hoi_gio_mo_cua"), ("mấy h quán đóng", "hoi_gio_mo_cua"), ("chủ nhật có mở không", "hoi_gio_mo_cua"),
    ("cho mình sdt đặt bàn", "hoi_lien_he"), ("hotline quán số mấy", "hoi_lien_he"), ("quán có zalo k", "hoi_lien_he"),
    ("quán có wifi k", "hoi_tien_ich"), ("có chỗ cắm sạc laptop không", "hoi_tien_ich"), ("có điều hòa không shop", "hoi_tien_ich"),
    ("xin menu với shop", "hoi_menu"), ("cho em xem thực đơn", "hoi_menu"), ("menu quán có gì", "hoi_menu"), ("gui minh menu nhe", "hoi_menu"),
    ("quán có các loại trà nào", "hoi_nhom_mon"), ("bên mình có sinh tố gì", "hoi_nhom_mon"), ("có bánh ngọt gì không", "hoi_nhom_mon"),
    ("trà đào giá bao nhiêu vậy", "hoi_gia"), ("bạc xỉu size L bao nhiêu tiền", "hoi_gia"), ("cf muối bn thế", "hoi_gia"), ("ly trà chanh giá nhiêu", "hoi_gia"),
    ("size M với L chênh nhau bao nhiêu ml", "hoi_size_topping"), ("có thêm thạch không", "hoi_size_topping"), ("topping bên mình có gì", "hoi_size_topping"),
    ("có khuyến mãi gì cho sinh viên không", "hoi_khuyen_mai"), ("hôm nay có ưu đãi nào k", "hoi_khuyen_mai"), ("km tháng này sao shop", "hoi_khuyen_mai"), ("có code giảm giá không", "hoi_khuyen_mai"),
    ("gợi ý mình món nào ngon với", "goi_y_mon"), ("món nào hot nhất quán", "goi_y_mon"), ("mình đang buồn ngủ nên uống gì", "goi_y_mon"), ("muốn uống món ít ngọt", "goi_y_mon"),
    ("mình muốn đặt đồ uống", "dat_don"), ("cho mình 2 ly trà vải size M", "dat_don"), ("em lấy 1 cf sữa mang đi", "dat_don"), ("order 3 ly bạc xỉu giúp mình", "dat_don"),
    ("quán nhận chuyển khoản không", "thanh_toan"), ("thanh toán qua momo được không", "thanh_toan"), ("cho mình xin stk", "thanh_toan"),
    ("hủy giúp mình đơn vừa đặt", "huy_don"), ("mình không lấy nữa nhé hủy đơn", "huy_don"), ("cancel don giup minh", "huy_don"),
    ("đổi sang size L nhé", "doi_don"), ("bỏ giúp mình ly trà vải", "doi_don"), ("thêm 1 ly nữa nha", "doi_don"),
    ("quán có ship không", "hoi_giao_hang"), ("ship đến Kim Liên được không", "hoi_giao_hang"), ("phí giao hàng bao nhiêu thế", "hoi_giao_hang"), ("freeship từ mấy k", "hoi_giao_hang"),
    ("đơn mình xong chưa shop", "hoi_tinh_trang_don"), ("kiểm tra giúp mình đơn vừa đặt", "hoi_tinh_trang_don"), ("sao chưa thấy đơn của mình", "hoi_tinh_trang_don"),
    ("mình muốn phản ánh về đồ uống", "gop_y_khieu_nai"), ("nước hôm qua nhạt quá", "gop_y_khieu_nai"), ("nhân viên phục vụ rất dễ thương", "gop_y_khieu_nai"), ("mình không hài lòng về đơn hôm nay", "gop_y_khieu_nai"),
    ("cho mình gặp quản lý", "gap_nhan_vien"), ("muốn nói chuyện với người thật", "gap_nhan_vien"), ("chuyển nhân viên giúp em", "gap_nhan_vien"),
    # câu ngoài kịch bản: 
    ("quán có nhận tổ chức sinh nhật không", None), ("tuyển part-time không bạn", None), ("hôm nay thời tiết thế nào", None), ("bạn bao nhiêu tuổi", None),
]

def run_eval(verbose=True):
    load_menu(); build_clf()
    ok = 0; per = defaultdict(lambda: [0, 0]); wrong = []
    for text, gold in EVAL_SET:
        norm, ent, items = extract_entities(text)
        pred, conf, _ = classify(norm, ent, items)
        per[gold or "fallback"][1] += 1
        if pred == gold: ok += 1; per[gold or "fallback"][0] += 1
        else: wrong.append((text, gold, pred, conf))
    acc = 100 * ok / len(EVAL_SET)
    if verbose:
        print(f"Độ chính xác nhận diện intent: {ok}/{len(EVAL_SET)} = {acc:.1f}%")
        for k, (a, b) in sorted(per.items()): print(f"  {k:20s} {a}/{b}")
        for w in wrong: print("  SAI:", w)
    return {"acc": acc, "n": len(EVAL_SET), "ok": ok, "per": dict(per), "wrong": wrong}

def stats(verbose=True):
    n_int = len(INTENTS); n_ph = sum(len(v) for v in INTENTS.values())
    n_ent = len(ENTITIES) + 5; n_syn = sum(len(v) for v in ENTITIES.values())
    d = {"intents": n_int, "phrases": n_ph, "entities": n_ent, "synonyms": n_syn,
         "per_intent": {k: len(v) for k, v in INTENTS.items()}, "menu_items": len(MENU)}
    if verbose: print(json.dumps(d, ensure_ascii=False, indent=2))
    return d

# 8. KẾT NỐI MESSENGER (webhook)
def fb_send(psid, payload):
    tok = os.environ.get("PAGE_ACCESS_TOKEN")
    if not tok:
        print("[Messenger] (chưa có PAGE_ACCESS_TOKEN) ->", json.dumps(payload, ensure_ascii=False)[:150]); return
    url = "https://graph.facebook.com/v19.0/me/messages?access_token=" + urllib.parse.quote(tok)
    body = json.dumps({"recipient": {"id": psid}, "messaging_type": "RESPONSE", "message": payload}).encode("utf-8")
    try:
        urllib.request.urlopen(urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}), timeout=8).read()
    except Exception as ex:
        print("[Messenger] lỗi gửi:", ex)


def to_fb(reply):
    if reply["t"] in ("text", "system"): return {"text": reply["text"][:1900]}
    if reply["t"] == "quick":
        qr = [{"content_type": "text", "title": o[:20], "payload": o} for o in reply["options"][:13]]
        return {"text": reply["text"] or "Bạn chọn nhé:", "quick_replies": qr}
    if reply["t"] == "cards":
        els = [{"title": c["title"][:80], "subtitle": (c["desc"] + " " + c.get("price", ""))[:80],
                "buttons": [{"type": "postback", "title": c["btn"][:20], "payload": c["send"]}]} for c in reply["items"][:10]]
        return {"attachment": {"type": "template", "payload": {"template_type": "generic", "elements": els}}}
    if reply["t"] == "summary":
        return {"text": ptxt([reply])[:1900]}
    return {"text": ""}


def messenger_event(body):
    for entry in body.get("entry", []):
        for ev in entry.get("messaging", []):
            psid = ev["sender"]["id"]
            msg = ev.get("message") or {}
            text = msg.get("text") or (ev.get("postback") or {}).get("payload") or ""
            img = any(a.get("type") == "image" for a in msg.get("attachments", []))
            res = handle(psid, text, image=img)
            for r in res["replies"]: fb_send(psid, to_fb(r))

# 9. GIAO DIỆN WEB (HTML nhúng sẵn)

BASE_CSS = """
*{box-sizing:border-box}body{margin:0;font-family:'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:#eef1f5;color:#1c1e21}
a{color:#0866ff;text-decoration:none}
.top{background:#fff;border-bottom:1px solid #dde1e6;padding:12px 20px;display:flex;gap:18px;align-items:center;font-weight:600}
.top a{color:#444;font-weight:500}.top a.on{color:#0866ff;border-bottom:2px solid #0866ff}
table{border-collapse:collapse;width:100%;background:#fff}th,td{border:1px solid #dfe3e8;padding:7px 10px;font-size:13px;text-align:left;vertical-align:top}
th{background:#f3f5f8}h1{font-size:20px;margin:18px 20px 8px}h2{font-size:16px;margin:22px 20px 8px}.wrap{padding:0 20px 24px}
"""

NAV = """<div class="top"><span>☕ AhaBot</span><a href="/">Chat</a><a href="/staff">Nhân viên</a><a href="/sheet">Bảng đơn hàng</a><a href="/nlu">Kiểm tra NLU</a><a href="/data">Dữ liệu</a><a href="/comments">Comment fanpage</a></div>"""

CHAT_HTML = r"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aha Cafe Tôn Thất Tùng – Messenger (mô phỏng)</title><style>
*{box-sizing:border-box}html,body{height:100%;margin:0}body{font-family:'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:#d9dde3;display:flex;justify-content:center}
.phone{width:100%;max-width:430px;height:100vh;background:#fff;display:flex;flex-direction:column;box-shadow:0 0 30px rgba(0,0,0,.15)}
.hd{display:flex;align-items:center;gap:10px;padding:10px 12px;border-bottom:1px solid #e4e6eb;background:#fff}
.av{width:40px;height:40px;border-radius:50%;background:linear-gradient(135deg,#ff7043,#f4511e);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:18px;position:relative}
.av:after{content:"";position:absolute;right:0;bottom:0;width:11px;height:11px;background:#31a24c;border:2px solid #fff;border-radius:50%}
.hd .n{font-weight:700;font-size:15px}.hd .s{font-size:12px;color:#65676b}.hd .dbg{margin-left:auto;font-size:11px;border:1px solid #ccd0d5;border-radius:12px;padding:3px 8px;cursor:pointer;color:#65676b;background:#fff}
#chat{flex:1;overflow-y:auto;padding:12px 10px;background:#fff}
.row{display:flex;margin:3px 0;align-items:flex-end;gap:6px}.row.u{justify-content:flex-end}
.mini{width:26px;height:26px;border-radius:50%;background:linear-gradient(135deg,#ff7043,#f4511e);color:#fff;font-size:12px;display:flex;align-items:center;justify-content:center;flex:none;font-weight:700}
.b{max-width:78%;padding:8px 12px;border-radius:18px;font-size:14.5px;line-height:1.38;white-space:pre-wrap;word-wrap:break-word}
.row.b2 .b{background:#e9ebee}.row.u .b{background:#0084ff;color:#fff}
.sys{text-align:center;color:#8a8d91;font-size:12px;margin:8px 0}
.qr{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 8px 32px}.qr button{background:#fff;color:#0866ff;border:1px solid #0866ff;border-radius:18px;padding:6px 12px;font-size:13.5px;cursor:pointer}
.qr button:disabled{opacity:.35;cursor:default}
.cards{display:flex;gap:8px;overflow-x:auto;margin:4px 0 8px 32px;padding-bottom:4px}
.card{flex:none;width:190px;border:1px solid #e4e6eb;border-radius:14px;overflow:hidden;background:#fff}
.card .tile{height:78px;display:flex;align-items:center;justify-content:center;font-size:38px;color:#fff}
.card .ct{padding:8px 10px}.card .ct b{font-size:14px}.card .ct div{font-size:12px;color:#65676b;margin-top:2px}.card .ct .p{color:#d84315;font-weight:600;font-size:12.5px}
.card button{display:block;width:100%;border:0;border-top:1px solid #e4e6eb;background:#fff;color:#0866ff;padding:8px;font-weight:600;font-size:13px;cursor:pointer}
.sum{margin:4px 0 8px 32px;border:1px solid #e4e6eb;border-radius:14px;padding:10px 12px;background:#fafafa;font-size:13.5px;max-width:330px}
.sum h4{margin:0 0 6px;font-size:14px}.sum .r{display:flex;justify-content:space-between;gap:10px;padding:2px 0}.sum .m{color:#65676b}.sum hr{border:0;border-top:1px dashed #ccd0d5;margin:6px 0}.sum .tot{font-weight:700;color:#d84315}
.dbgline{font-size:10.5px;color:#8a8d91;margin:0 0 4px 32px;font-family:Consolas,monospace}
.typing .b{padding:10px 14px}.dots span{display:inline-block;width:7px;height:7px;margin:0 2px;background:#8a8d91;border-radius:50%;animation:bl 1s infinite}.dots span:nth-child(2){animation-delay:.2s}.dots span:nth-child(3){animation-delay:.4s}
@keyframes bl{0%,60%,100%{opacity:.3}30%{opacity:1}}
.inp{display:flex;align-items:center;gap:8px;padding:8px 10px;border-top:1px solid #e4e6eb;background:#fff}
.inp input[type=text]{flex:1;border:0;background:#f0f2f5;border-radius:20px;padding:10px 14px;font-size:14.5px;outline:none}
.inp button{border:0;background:none;font-size:20px;cursor:pointer;color:#0084ff}
</style></head><body><div class="phone">
<div class="hd"><div class="av">A</div><div><div class="n">Aha Cafe Tôn Thất Tùng</div><div class="s">Chatbot · Thường trả lời ngay</div></div><span class="dbg" id="dbgbtn">NLU: tắt</span></div>
<div id="chat"></div>
<div class="inp"><button id="img" title="Gửi ảnh">📷</button><input type="text" id="msg" placeholder="Aa" autocomplete="off"><button id="send">➤</button></div></div>
<script>
let sid; try{sid=localStorage.getItem('aha_sid')}catch(e){} if(!sid){sid='w'+Math.random().toString(36).slice(2,10);try{localStorage.setItem('aha_sid',sid)}catch(e){}}
const q=new URLSearchParams(location.search); if(q.get('sid')) sid=q.get('sid'); let debug=q.get('debug')==='1';
const chat=document.getElementById('chat'), msg=document.getElementById('msg'); const FAST=q.get('fast')==='1';
const dbgbtn=document.getElementById('dbgbtn'); function setDbg(){dbgbtn.textContent='NLU: '+(debug?'bật':'tắt')} setDbg();
dbgbtn.onclick=()=>{debug=!debug;setDbg()};
const sleep=ms=>new Promise(r=>setTimeout(r,FAST?5:ms));
function scroll(){chat.scrollTop=chat.scrollHeight}
function el(tag,cls,txt){const e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e}
function bubble(text,who){const r=el('div','row '+(who==='u'?'u':'b2'));if(who!=='u')r.appendChild(el('div','mini','A'));r.appendChild(el('div','b',text));chat.appendChild(r);scroll();return r}
function disableChips(){document.querySelectorAll('.qr button').forEach(b=>b.disabled=true)}
function render(r){
 if(r.t==='text'){bubble(r.text.replace(/\*\*/g,''),'b')}
 else if(r.t==='system'){chat.appendChild(el('div','sys',r.text))}
 else if(r.t==='quick'){if(r.text)bubble(r.text,'b');const d=el('div','qr');r.options.forEach(o=>{const b=el('button','',o);b.onclick=()=>{disableChips();send(o)};d.appendChild(b)});chat.appendChild(d)}
 else if(r.t==='cards'){const d=el('div','cards');r.items.forEach(c=>{const k=el('div','card');const t=el('div','tile',c.emoji);t.style.background=c.color;k.appendChild(t);const ct=el('div','ct');ct.appendChild(el('b','',c.title));ct.appendChild(el('div','',c.desc));if(c.price)ct.appendChild(el('div','p',c.price));k.appendChild(ct);const b=el('button','',c.btn);b.onclick=()=>{disableChips();send(c.send)};k.appendChild(b);d.appendChild(k)});chat.appendChild(d)}
 else if(r.t==='summary'){const s=el('div','sum');s.appendChild(el('h4','','🧾 '+r.title));r.rows.forEach(x=>{const d=el('div','r');d.appendChild(el('span','',x.l));d.appendChild(el('span','',x.v));s.appendChild(d)});
  if(r.meta.length){s.appendChild(el('hr'));r.meta.forEach(x=>{const d=el('div','r m');d.appendChild(el('span','',x.l));d.appendChild(el('span','',x.v));s.appendChild(d)})}
  s.appendChild(el('hr'));r.foot.forEach(x=>{const d=el('div','r'+(x.b?' tot':''));d.appendChild(el('span','',x.l));d.appendChild(el('span','',x.v));s.appendChild(d)});chat.appendChild(s)}
 scroll()}
async function send(text,image){
 if(image){bubble('📷 [Hình ảnh]','u')}else{if(!text)return;bubble(text,'u')}
 msg.value='';
 const ty=el('div','row typing b2');ty.appendChild(el('div','mini','A'));const b=el('div','b');b.innerHTML='<span class="dots"><span></span><span></span><span></span></span>';ty.appendChild(b);chat.appendChild(ty);scroll();
 let data;try{const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sid:sid,text:text||'',image:!!image})});data=await res.json()}catch(e){ty.remove();bubble('Lỗi kết nối máy chủ.','b');return}
 await sleep(450);ty.remove();
 for(const r of data.replies){render(r);await sleep(260)}
 if(debug){const d=data.debug;chat.appendChild(el('div','dbgline',`intent=${d.intent} · conf=${d.conf} · ${d.ms} ms`+(d.state?` · state=${d.state}`:'')));scroll()}
}
document.getElementById('send').onclick=()=>send(msg.value.trim());
msg.addEventListener('keydown',e=>{if(e.key==='Enter')send(msg.value.trim())});
document.getElementById('img').onclick=()=>send('',true);
(async()=>{const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sid:sid,text:'__start__'})});const d=await res.json();chat.appendChild(el('div','sys','Hôm nay'));for(const r of d.replies){render(r);await sleep(200)}})();
</script></body></html>"""

STAFF_HTML = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Nhân viên quầy – Aha Cafe</title><style>""" + BASE_CSS + """
.kpi{display:flex;gap:14px;padding:14px 20px}.kpi div{flex:1;background:#fff;border:1px solid #dfe3e8;border-radius:10px;padding:12px 16px}.kpi b{font-size:24px;display:block}.kpi span{color:#65676b;font-size:13px}
.st{display:inline-block;padding:2px 10px;border-radius:12px;font-size:12px;font-weight:600}.s0{background:#fff3cd;color:#8a6d00}.s1{background:#cfe2ff;color:#0a4aa3}.s2{background:#d1e7dd;color:#0f5132}.s3{background:#f8d7da;color:#842029}
button.a{border:1px solid #c5cad1;background:#fff;border-radius:6px;padding:3px 9px;font-size:12px;cursor:pointer;margin-right:4px}button.a:hover{background:#f0f2f5}
.nt{margin:0 20px;background:#fff;border:1px solid #dfe3e8;border-radius:10px;padding:8px 14px;font-size:13px;max-height:170px;overflow:auto}.nt div{padding:3px 0;border-bottom:1px dashed #e4e6eb}.nt b{color:#d84315}
</style></head><body>""" + NAV + """
<h1>Màn hình nhân viên quầy pha chế</h1><div class="kpi" id="kpi"></div>
<div class="wrap"><table><thead><tr><th>Mã đơn</th><th>Giờ</th><th>Khách</th><th>Hình thức</th><th>Món</th><th>Tổng</th><th>Thanh toán</th><th>Trạng thái</th><th>Thao tác</th></tr></thead><tbody id="tb"></tbody></table></div>
<h2>🔔 Thông báo từ chatbot</h2><div class="nt" id="nt"></div>
<script>
function fmt(v){return Number(v).toLocaleString('vi-VN')+'đ'}
async function setSt(id,s){await fetch('/api/status',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:id,status:s})});load()}
async function load(){const r=await (await fetch('/api/orders')).json();const tb=document.getElementById('tb');tb.innerHTML='';let doanh=0,cho=0,n=0;
 r.orders.slice().reverse().forEach(o=>{n++;if(o.trang_thai!=='Đã hủy')doanh+=Number(o.tong_tien);if(o.trang_thai==='Mới')cho++;
  const cls={'Mới':'s0','Đang pha chế':'s1','Hoàn thành':'s2','Đã hủy':'s3'}[o.trang_thai];
  const tr=document.createElement('tr');tr.innerHTML=`<td><b>${o.ma_don}</b></td><td>${o.thoi_gian.slice(11,16)}</td><td>${o.ten_khach}<br><small>${o.sdt}</small></td><td>${o.hinh_thuc}${o.dia_chi?'<br><small>'+o.dia_chi+'</small>':''}</td><td>${o.mon}${o.ghi_chu?'<br><small>📌 '+o.ghi_chu+'</small>':''}</td><td>${fmt(o.tong_tien)}</td><td>${o.thanh_toan}</td><td><span class="st ${cls}">${o.trang_thai}</span></td><td></td>`;
  const td=tr.lastChild;[['Nhận pha chế','Đang pha chế'],['Hoàn thành','Hoàn thành'],['Hủy','Đã hủy']].forEach(([l,s])=>{const b=document.createElement('button');b.className='a';b.textContent=l;b.onclick=()=>setSt(o.ma_don,s);td.appendChild(b)});tb.appendChild(tr)});
 document.getElementById('kpi').innerHTML=`<div><b>${n}</b><span>Tổng số đơn</span></div><div><b>${cho}</b><span>Đơn mới chờ nhận</span></div><div><b>${fmt(doanh)}</b><span>Doanh thu (không tính đơn hủy)</span></div>`;
 document.getElementById('nt').innerHTML=r.notifs.slice().reverse().map(x=>`<div><b>[${x.t}] ${x.loai}</b> – ${x.nd}</div>`).join('')||'<div>Chưa có thông báo</div>'}
load();setInterval(load,3000);
</script></body></html>"""

NLU_HTML = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Kiểm tra NLU</title><style>""" + BASE_CSS + """
.box{background:#fff;border:1px solid #dfe3e8;border-radius:10px;padding:16px;margin:10px 20px}input{width:100%;padding:10px 12px;font-size:15px;border:1px solid #c5cad1;border-radius:8px}
.bar{display:flex;align-items:center;gap:8px;margin:5px 0;font-size:13px}.bar i{display:block;height:14px;background:#0866ff;border-radius:3px}.bar.top i{background:#e8590c}code{background:#f3f5f8;padding:2px 6px;border-radius:4px}
.tag{display:inline-block;background:#e7f1ff;color:#0a4aa3;border-radius:10px;padding:2px 9px;margin:2px;font-size:12.5px}
</style></head><body>""" + NAV + """<h1>Bảng kiểm tra NLU (Intent &amp; Entity)</h1>
<div class="box"><input id="q" placeholder="Nhập câu của khách, ví dụ: cho minh 2 cf muoi size L it da" autofocus><div style="margin-top:6px;font-size:12px;color:#65676b">Nhấn Enter để phân tích – không ảnh hưởng tới phiên chat.</div></div>
<div class="box" id="out" style="display:none"></div>
<script>
const q=document.getElementById('q');
async function go(){const t=q.value.trim();if(!t)return;const r=await (await fetch('/api/nlu',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t})})).json();
 const o=document.getElementById('out');o.style.display='block';
 const mx=Math.max(...r.ranked.map(x=>x[1]),0.01);
 let h=`<div><b>Văn bản gốc:</b> ${t.replace(/</g,'&lt;')}</div><div><b>Sau chuẩn hóa:</b> <code>${r.norm}</code></div>`;
 h+=`<div style="margin:10px 0"><b>Intent dự đoán:</b> <span class="tag" style="background:${r.intent?'#d1e7dd':'#f8d7da'};color:#000">${r.intent||'FALLBACK (dưới ngưỡng '+r.threshold+')'}</span> – độ tin cậy <b>${r.conf}</b></div>`;
 h+='<div><b>Top điểm intent:</b></div>'+r.ranked.map((x,i)=>`<div class="bar ${i==0?'top':''}"><span style="width:150px">${x[0]}</span><i style="width:${Math.round(x[1]/mx*260)}px"></i><span>${x[1].toFixed(3)}</span></div>`).join('');
 h+='<div style="margin-top:10px"><b>Entity trích xuất:</b></div>';
 const ks=Object.keys(r.ent);h+=ks.length?'<table><tr><th>Entity</th><th>Giá trị / từ khớp</th></tr>'+ks.map(k=>`<tr><td>${k}</td><td>${r.ent[k].map(v=>'<span class="tag">'+v+'</span>').join('')}</td></tr>`).join('')+'</table>':'<i>Không có</i>';
 o.innerHTML=h}
q.addEventListener('keydown',e=>{if(e.key==='Enter')go()});
</script></body></html>"""

COMMENTS_HTML = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Comment fanpage</title><style>""" + BASE_CSS + """
.post{max-width:560px;margin:18px auto;background:#fff;border:1px solid #dfe3e8;border-radius:10px}.ph{display:flex;gap:10px;align-items:center;padding:12px}
.av{width:38px;height:38px;border-radius:50%;background:linear-gradient(135deg,#ff7043,#f4511e);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700}
.img{height:190px;background:linear-gradient(135deg,#6d4c41,#bcaaa4);display:flex;align-items:center;justify-content:center;font-size:80px}.cap{padding:12px;font-size:14.5px}
.cm{display:flex;gap:8px;padding:6px 12px}.cm .a{width:30px;height:30px;border-radius:50%;background:#cfd8dc;flex:none;display:flex;align-items:center;justify-content:center;font-size:13px}
.bub{background:#f0f2f5;border-radius:16px;padding:7px 12px;font-size:13.5px}.bub b{display:block;font-size:12.5px}.rep{margin-left:38px}.rep .bub{background:#e7f1ff}.note{margin:2px 0 0 38px;font-size:11.5px;color:#65676b}
.inp{display:flex;gap:8px;padding:10px 12px}.inp input{flex:1;border:1px solid #ccd0d5;border-radius:18px;padding:8px 12px}.inp button{border:0;background:#0866ff;color:#fff;border-radius:18px;padding:8px 14px}
</style></head><body>""" + NAV + """<div class="post"><div class="ph"><div class="av">A</div><div><b>Aha Cafe Tôn Thất Tùng</b><br><small>Bài đăng · Công khai</small></div></div>
<div class="img">☕</div><div class="cap">☕ Cà phê muối – món best-seller của Aha! Ghé Aha Cafe Tôn Thất Tùng thưởng thức nhé 💛</div><div id="cms"></div>
<div class="inp"><input id="ci" placeholder="Viết bình luận..."><button onclick="add()">Gửi</button></div></div>
<script>
const demo=["Cà phê muối size L bao nhiêu vậy shop?","Quán mở cửa đến mấy giờ ạ?","Có khuyến mãi cho sinh viên không?","Nhìn ngon quá, mai mình ghé nhé","Hôm qua mình uống bị nhạt, thất vọng quá","Quán ở đâu vậy ad?","Mua sỉ 50 ly có giá riêng không?"];
async function addC(t){const r=await (await fetch('/api/comment',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t})})).json();
 const d=document.createElement('div');d.innerHTML=`<div class="cm"><div class="a">👤</div><div><div class="bub"><b>Khách hàng</b>${t.replace(/</g,'&lt;')}</div></div></div>`+
 (r.reply?`<div class="cm rep"><div class="a" style="background:#f4511e;color:#fff">A</div><div><div class="bub"><b>Aha Cafe Tôn Thất Tùng (bot)</b>${r.reply}</div></div></div><div class="note">intent: ${r.intent}${r.inbox?' · đã gửi tin nhắn riêng (inbox)':''}</div>`:`<div class="note">intent: ${r.intent} · ${r.note||'không trả lời tự động'}</div>`);
 document.getElementById('cms').appendChild(d)}
function add(){const i=document.getElementById('ci');if(i.value.trim()){addC(i.value.trim());i.value=''}}
(async()=>{for(const t of demo)await addC(t)})();
</script></body></html>"""


def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def page(title, body):
    return f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>{title}</title><style>{BASE_CSS}</style></head><body>{NAV}{body}</body></html>'


def data_page():
    h = "<h1>Dữ liệu huấn luyện chatbot</h1><div class='wrap'>"
    h += f"<p>Số intent: <b>{len(INTENTS)}</b> · Số training phrase: <b>{sum(len(v) for v in INTENTS.values())}</b> · Số entity: <b>{len(ENTITIES) + 5}</b> · Số món trong menu: <b>{len(MENU)}</b></p>"
    h += "<h2>1. Entities (từ khóa &amp; từ đồng nghĩa)</h2><table><tr><th>Entity</th><th>Từ đồng nghĩa (đã chuẩn hóa, không dấu)</th></tr>"
    for k, v in ENTITIES.items(): h += f"<tr><td><b>{k}</b></td><td>{esc(', '.join(v))}</td></tr>"
    h += "<tr><td><b>eMon</b></td><td>(tự sinh từ menu.csv: tên món + từ khóa từng món)</td></tr>"
    h += "<tr><td><b>eSoLuong / eSDT / eTenKhach / eDiaChiGiao</b></td><td>(trích xuất bằng biểu thức chính quy và luật hội thoại)</td></tr></table>"
    h += "<h2>2. Intents &amp; training phrases</h2><table><tr><th>Intent</th><th>Số câu</th><th>Ví dụ training phrase</th></tr>"
    for k, v in INTENTS.items(): h += f"<tr><td><b>{k}</b></td><td>{len(v)}</td><td>{esc(' | '.join(v[:5]))}</td></tr>"
    h += "</table><h2>3. Menu (menu.csv)</h2><table><tr><th>Mã</th><th>Nhóm</th><th>Tên món</th><th>Giá M</th><th>Giá L</th><th>Mô tả</th><th>Từ khóa</th></tr>"
    for m in MENU: h += f'<tr><td>{m["id"]}</td><td>{GROUPS[m["nhom"]]["ten"]}</td><td>{m["ten"]}</td><td>{fmt(m["gia_M"])}</td><td>{fmt(m["gia_L"]) if m["gia_L"] else "–"}</td><td>{esc(m["mo_ta"])}</td><td>{esc("; ".join(m["tu_khoa"][:3]))}</td></tr>'
    h += "</table><h2>4. Khuyến mãi (promos.csv)</h2><table><tr><th>Mã</th><th>Tên</th><th>Mô tả</th><th>Đang áp dụng</th></tr>"
    for p in PROMOS: h += f'<tr><td>{p["ma"]}</td><td>{p["ten"]}</td><td>{p["mo_ta"]}</td><td>{"✔" if p["dang_ap_dung"] == "1" else "✘"}</td></tr>'
    return page("Dữ liệu", h + "</table></div>")


def sheet_page():
    rows = read_orders()
    cols = ORDER_COLS
    letters = "ABCDEFGHIJKLMNO"
    css = """<style>.sh{margin:0 20px}.bar{background:#fff;border:1px solid #dfe3e8;border-bottom:0;padding:8px 12px;font-weight:600;border-radius:8px 8px 0 0}
    .sh th.l{background:#e8eaed;text-align:center;color:#444;font-weight:500}.sh td.n{background:#e8eaed;text-align:center;color:#444;width:34px}.sh th{background:#f8f9fa}
    .sh td{white-space:nowrap;font-size:12px}.tabs{margin:0 20px;background:#f1f3f4;border:1px solid #dfe3e8;padding:6px 12px;font-size:13px}.tabs span{background:#fff;border-bottom:3px solid #188038;padding:4px 14px;font-weight:600}</style>"""
    h = css + "<h1>Bảng đơn hàng – xem trước dữ liệu orders.csv</h1><div class='sh'><div class='bar'>📗 Aha_Orders <small style='font-weight:400;color:#65676b'>(bản xem trước; có thể đồng bộ sang Google Sheets qua Apps Script)</small></div>"
    h += "<table><tr><th class='l'></th>" + "".join(f"<th class='l'>{letters[i]}</th>" for i in range(len(cols))) + "</tr>"
    h += "<tr><td class='n'>1</td>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr>"
    for i, r in enumerate(rows, 2):
        h += f"<tr><td class='n'>{i}</td>" + "".join(f"<td>{esc(r[c])}</td>" for c in cols) + "</tr>"
    h += "</table></div><div class='tabs'><span>Don_hang</span></div>"
    return page("Bảng đơn hàng", h)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        b = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)

    def _json(self, obj, code=200): self._send(code, json.dumps(obj, ensure_ascii=False), "application/json; charset=utf-8")

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); path = u.path
        if path == "/": self._send(200, CHAT_HTML)
        elif path == "/staff": self._send(200, STAFF_HTML)
        elif path == "/nlu": self._send(200, NLU_HTML)
        elif path == "/comments": self._send(200, COMMENTS_HTML)
        elif path == "/data": load_menu(); self._send(200, data_page())
        elif path == "/sheet": self._send(200, sheet_page())
        elif path == "/api/orders": self._json({"orders": read_orders(), "notifs": NOTIFS[-30:]})
        elif path == "/webhook":
            qs = urllib.parse.parse_qs(u.query)
            if qs.get("hub.verify_token", [""])[0] == os.environ.get("VERIFY_TOKEN", "aha_verify"):
                self._send(200, qs.get("hub.challenge", [""])[0], "text/plain")
            else: self._send(403, "forbidden", "text/plain")
        else: self._send(404, "Not found", "text/plain")

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        try: body = json.loads(self.rfile.read(n) or b"{}")
        except Exception: body = {}
        path = urllib.parse.urlparse(self.path).path
        if path == "/api/chat":
            self._json(handle(body.get("sid", "anon"), body.get("text", ""), image=bool(body.get("image"))))
        elif path == "/api/nlu":
            norm, ent, items = extract_entities(body.get("text", ""))
            intent, conf, ranked = classify(norm, ent, items)
            self._json({"norm": norm, "intent": intent, "conf": conf, "ranked": ranked, "ent": ent, "threshold": FALLBACK_THRESHOLD})
        elif path == "/api/status":
            self._json({"ok": set_order_status(body.get("id"), body.get("status"))})
        elif path == "/api/comment":
            txt = (body.get("text") or "").strip()
            norm, ent, items = extract_entities(txt)
            intent, conf, _ = classify(norm, ent, items)
            if intent in ("hoi_gia", "hoi_gio_mo_cua", "hoi_khuyen_mai", "hoi_dia_chi", "hoi_menu", "hoi_giao_hang", "hoi_lien_he", "hoi_tien_ich"):
                ans = info_reply(new_session("cm"), intent, txt, norm, ent, items)
                rep = re.sub(r"\s+", " ", ptxt(ans[:1])) if ans else ""
                self._json({"intent": intent, "reply": rep, "inbox": intent in ("hoi_gia", "hoi_khuyen_mai", "hoi_menu")})
            elif intent == "gop_y_khieu_nai":
                self._json({"intent": intent, "reply": "Aha rất xin lỗi vì trải nghiệm chưa tốt của bạn 🙏 Quán đã nhắn tin riêng để hỗ trợ bạn ngay ạ.", "inbox": True})
            else:
                self._json({"intent": intent or "fallback", "reply": "", "inbox": False, "note": "chuyển nhân viên xem xét"})
        elif path == "/webhook":
            threading.Thread(target=messenger_event, args=(body,), daemon=True).start(); self._send(200, "EVENT_RECEIVED", "text/plain")
        else: self._send(404, "Not found", "text/plain")


def init():
    load_menu(); build_clf()


def main():
    global DATA_DIR
    ap = argparse.ArgumentParser(description="AhaBot – chatbot tư vấn & nhận đơn cho Aha Cafe")
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8000)))
    ap.add_argument("--test", action="store_true"); ap.add_argument("--eval", action="store_true"); ap.add_argument("--stats", action="store_true")
    ap.add_argument("--cli", action="store_true", help="chat thử trên dòng lệnh")
    a = ap.parse_args()
    if a.test: run_tests(); return
    init()
    if a.eval: run_eval(); return
    if a.stats: stats(); return
    if a.cli:
        print("AhaBot CLI – gõ 'exit' để thoát"); sid = "cli"
        while True:
            try: t = input("Bạn: ")
            except EOFError: break
            if t.strip() == "exit": break
            print("Bot:\n" + ptxt(handle(sid, t)["replies"]))
        return
    srv = ThreadingHTTPServer(("0.0.0.0", a.port), Handler)
    print(f"AhaBot đang chạy: http://localhost:{a.port}   (nhân viên: /staff, dữ liệu: /data, kiểm tra NLU: /nlu)")
    try: srv.serve_forever()
    except KeyboardInterrupt: print("\nĐã dừng.")


if __name__ == "__main__":
    main()
