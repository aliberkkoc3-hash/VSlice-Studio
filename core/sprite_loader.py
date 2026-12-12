import os
from PIL import Image, ImageTk, ImageEnhance
from core.font_loader import FontLoader

class SpriteLoader:
    _arrow_cache = {}
    _hold_raw_cache = {}
    _hold_tk_cache = {}

    @classmethod
    def _clean_white_bg_if_needed(cls, img):
        """Gorselde arka plan seffaf degilse (beyaz kalmissa) dis beyazligi temizler."""
        img = img.convert("RGBA")
        w, h = img.size
        corners = [
            img.getpixel((0, 0)),
            img.getpixel((w - 1, 0)),
            img.getpixel((0, h - 1)),
            img.getpixel((w - 1, h - 1))
        ]
        # Koseler opak ve cok acik beyazsa floodfill ile dis beyazligi seffaf yap
        if all(c[3] > 240 and c[0] > 235 and c[1] > 235 and c[2] > 235 for c in corners):
            from PIL import ImageDraw
            for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
                if img.getpixel(seed)[3] > 0:
                    ImageDraw.floodfill(img, seed, (0, 0, 0, 0), thresh=35)
        return img

    @classmethod
    def _slice_columns(cls, filename):
        path = FontLoader._resource_path(filename)
        if not os.path.exists(path):
            return None

        img = cls._clean_white_bg_if_needed(Image.open(path))
        alpha = img.split()[3]
        mask = alpha.point(lambda p: 255 if p > 15 else 0)
        bbox = mask.getbbox()
        if not bbox:
            return None

        cropped = img.crop(bbox)
        w, h = cropped.size

        m_crop = cropped.split()[3].point(lambda p: 1 if p > 15 else 0)
        col_sums = [sum(m_crop.getpixel((x, y)) for y in range(h)) for x in range(w)]

        segments = []
        in_seg = False
        seg_start = 0
        for x, val in enumerate(col_sums):
            if val > 0 and not in_seg:
                in_seg = True
                seg_start = x
            elif val == 0 and in_seg:
                in_seg = False
                if x - seg_start >= 8:
                    segments.append((seg_start, x))
        if in_seg and w - seg_start >= 8:
            segments.append((seg_start, w))

        if len(segments) != 4:
            step = w / 4.0
            segments = [(int(i * step), int((i + 1) * step)) for i in range(4)]

        items = []
        for x1, x2 in segments:
            sub = cropped.crop((x1, 0, x2, h))
            sub_mask = sub.split()[3].point(lambda p: 255 if p > 15 else 0)
            sb = sub_mask.getbbox()
            if sb:
                sub = sub.crop(sb)
            items.append(sub)

        return items

    @classmethod
    def get_arrow_sprites(cls, side, target_size=44):
        key = (side, target_size)
        if key in cls._arrow_cache:
            return cls._arrow_cache[key]

        filename = "ArrowsOpp.png" if side == "opp" else "ArrowsPlr.png"
        raw_arrows = cls._slice_columns(filename)
        if not raw_arrows or len(raw_arrows) < 4:
            cls._arrow_cache[key] = (None, None)
            return (None, None)

        normal_list = []
        receptor_list = []

        for arrow_img in raw_arrows:
            canvas_img = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
            aw, ah = arrow_img.size
            scale = min(target_size / float(aw), target_size / float(ah))
            nw = max(1, int(aw * scale))
            nh = max(1, int(ah * scale))
            resized = arrow_img.resize((nw, nh), Image.Resampling.LANCZOS)
            ox = (target_size - nw) // 2
            oy = (target_size - nh) // 2
            canvas_img.paste(resized, (ox, oy), resized)

            rec_img = canvas_img.copy()
            r, g, b, a = rec_img.split()
            a = a.point(lambda p: int(p * 0.45))
            rec_img = Image.merge("RGBA", (r, g, b, a))
            rec_img = ImageEnhance.Color(rec_img).enhance(0.55)

            normal_list.append(ImageTk.PhotoImage(canvas_img))
            receptor_list.append(ImageTk.PhotoImage(rec_img))

        cls._arrow_cache[key] = (normal_list, receptor_list)
        return cls._arrow_cache[key]

    @classmethod
    def _get_hold_parts_raw(cls, side):
        """
        HoldOpp.png veya HoldPlr.png sutunlarini 2 parcaya ayirir:
        - body: ust %76 (dikey tekrarlanan/uzatilan kristal govde)
        - tail: alt %24 (ezilmeyen sivri kristal ok ucu)
        """
        if side in cls._hold_raw_cache:
            return cls._hold_raw_cache[side]

        filename = "HoldOpp.png" if side == "opp" else "HoldPlr.png"
        cols = cls._slice_columns(filename)
        if not cols or len(cols) < 4:
            cls._hold_raw_cache[side] = None
            return None

        parts = []
        for col_img in cols:
            cw, ch = col_img.size
            split_y = int(ch * 0.76)
            # Govdenin en ustundeki siyah cerceveyi kesip kesintisiz doku al
            top_trim = min(8, split_y // 6)
            body = col_img.crop((0, top_trim, cw, split_y))
            tail = col_img.crop((0, split_y, cw, ch))
            parts.append((body, tail))

        cls._hold_raw_cache[side] = parts
        return parts

    @classmethod
    def get_hold_trail_sprite(cls, side, lane_idx, length_px, target_width=24):
        """
        Belirtilen piksel uzunlugunda kristal kuyruk + sabit oranli sivri uc PhotoImage uretir.
        """
        length_px = max(10, int(round(length_px)))
        # Bellek tasarrufu icin uzunlugu 2 piksel adimlarina yuvarla
        quant_len = (length_px // 2) * 2
        key = (side, lane_idx, quant_len, target_width)
        if key in cls._hold_tk_cache:
            return cls._hold_tk_cache[key]

        parts = cls._get_hold_parts_raw(side)
        if not parts:
            return None

        body_raw, tail_raw = parts[lane_idx % 4]

        # Sivri ucu (tail) oranini koruyarak genislige gore olcekle
        tw, th = tail_raw.size
        t_scale = target_width / float(tw)
        new_tw = max(1, int(tw * t_scale))
        new_th = max(1, int(th * t_scale))

        # Eger nota cok kisaysa ucu uzunluga sigdir
        if new_th >= quant_len:
            tail_resized = tail_raw.resize((new_tw, quant_len), Image.Resampling.LANCZOS)
            tk_img = ImageTk.PhotoImage(tail_resized)
            cls._hold_tk_cache[key] = tk_img
            return tk_img

        body_h = quant_len - new_th
        bw, bh = body_raw.size
        b_scale = target_width / float(bw)
        scaled_bh = max(1, int(bh * b_scale))
        body_unit = body_raw.resize((new_tw, scaled_bh), Image.Resampling.LANCZOS)
        tail_resized = tail_raw.resize((new_tw, new_th), Image.Resampling.LANCZOS)

        full_trail = Image.new("RGBA", (new_tw, quant_len), (0, 0, 0, 0))

        # Govde dokusunu dikeyde tekrarlayarak (tile) doşe ki kristal deseni ezilmesin
        y_cursor = 0
        while y_cursor < body_h:
            rem = body_h - y_cursor
            if rem >= scaled_bh:
                full_trail.paste(body_unit, (0, y_cursor))
                y_cursor += scaled_bh
            else:
                piece = body_unit.crop((0, 0, new_tw, rem))
                full_trail.paste(piece, (0, y_cursor))
                y_cursor += rem

        # En alta sivri kristal ok ucunu yapistir
        full_trail.paste(tail_resized, (0, body_h), tail_resized)

        # Cok fazla cache birikmesini onle
        if len(cls._hold_tk_cache) > 1500:
            cls._hold_tk_cache.clear()

        tk_img = ImageTk.PhotoImage(full_trail)
        cls._hold_tk_cache[key] = tk_img
        return tk_img
