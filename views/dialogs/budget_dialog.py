import datetime
import tkinter as tk
import tkinter.messagebox as mb
import customtkinter as ctk
from views.styles import *
from views.decorators import safe_execution
from utils.logger import logger

# Khai báo lớp BudgetWindow quản lý hạn mức ngân sách và mục tiêu tiết kiệm
class BudgetWindow(ctk.CTkToplevel):
    # Khởi tạo cửa sổ quản lý ngân sách
    def __init__(self, master, controller, icons, **kwargs):
        """
        Cửa sổ quản lý hạn mức chi tiêu và tiết kiệm cao cấp chứa nhiều tab chức năng.
        """
        super().__init__(master, **kwargs)
        self.title("Ngân sách & Tiết kiệm")
        self.geometry("820x620")
        self.transient(master)
        self.configure(fg_color=BG_COLOR)
        
        # Center dialog to parent window
        self.update_idletasks()
        x = master.winfo_x() + (master.winfo_width() // 2) - (820 // 2)
        y = master.winfo_y() + (master.winfo_height() // 2) - (620 // 2)
        self.geometry(f"+{x}+{y}")
        
        self.controller = controller
        self.icons = icons
        self.main_app = master
        
        self.show_message = master.show_message
        self.show_error = master.show_error
        
        self.setup_ui()

    # Bố trí các thành phần giao diện
    def setup_ui(self):
        # Thanh tiêu đề phụ
        hdr = ctk.CTkFrame(self, fg_color=PANEL_BG, corner_radius=0, height=48)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text=" Ngân sách & Tiết kiệm", image=self.icons.get('dialog_budget'), compound="left", font=FONT_TITLE, text_color=TEXT_MAIN).pack(side="left", padx=20, pady=12)

        # Trình chọn tháng
        now = datetime.datetime.now()
        
        # Trích xuất các tháng duy nhất hiện có từ các giao dịch
        months_set = {now.strftime("%Y-%m")} # Luôn bao gồm tháng hiện tại
        for t in self.main_app.transactions:
            try:
                dt = datetime.datetime.strptime(t['date'], "%d/%m/%Y %H:%M")
                months_set.add(dt.strftime("%Y-%m"))
            except ValueError:
                try:
                    dt = datetime.datetime.strptime(t['date'], "%d/%m/%Y")
                    months_set.add(dt.strftime("%Y-%m"))
                except ValueError:
                    pass
                    
        sorted_db_months = sorted(list(months_set), reverse=True)
        months = [f"{m[5:7]}/{m[0:4]}" for m in sorted_db_months]
        
        self._budget_month = tk.StringVar(value=months[0] if months else now.strftime("%m/%Y"))
        month_frame = ctk.CTkFrame(hdr, fg_color="transparent")
        month_frame.pack(side="right", padx=20)
        ctk.CTkLabel(month_frame, text="Tháng:", font=FONT_MAIN, text_color=TEXT_MUTED).pack(side="left", padx=(0, 6))
        
        month_opt = ctk.CTkOptionMenu(month_frame, values=months, variable=self._budget_month,
                                      width=120, height=30, font=FONT_MAIN,
                                      command=lambda _: self._budget_refresh())
        month_opt.pack(side="left")

        # Thanh chứa các Tab chuyển đổi
        self._budget_tab = tk.StringVar(value="budget")
        tab_bar = ctk.CTkFrame(self, fg_color=PANEL_BG, height=40, corner_radius=0)
        tab_bar.pack(fill="x")
        tab_bar.pack_propagate(False)
        self._budget_tab_btns = {}
        
        for lbl, key, icon_key in [(" Hạn mức", "budget", "budget"), (" Cảnh báo", "alerts", "alert"), (" Tiết kiệm", "savings", "savings")]:
            b = ctk.CTkButton(tab_bar, text=lbl, image=self.icons.get(icon_key), font=FONT_BUTTON,
                               fg_color="transparent", hover_color=PANEL_BG_HOVER,
                               height=40, corner_radius=0,
                               command=lambda k=key: self._budget_switch_tab(k))
            b.pack(side="left", padx=2)
            self._budget_tab_btns[key] = b

        self._budget_content = ctk.CTkFrame(self, fg_color=BG_COLOR)
        self._budget_content.pack(fill="both", expand=True, padx=0, pady=0)

        self._budget_switch_tab("budget")

    # Thay đổi tab hiển thị
    @safe_execution("Lỗi chuyển đổi tab ngân sách")
    def _budget_switch_tab(self, key):
        for k, b in self._budget_tab_btns.items():
            b.configure(fg_color=ACCENT_BLUE if k == key else "transparent")
        for w in self._budget_content.winfo_children():
            w.destroy()
        self._budget_tab.set(key)
        if key == "budget":
            self._render_budget_tab(self._budget_content)
        elif key == "alerts":
            self._render_alerts_tab(self._budget_content)
        else:
            self._render_savings_tab(self._budget_content)

    # Làm mới dữ liệu hiển thị ngân sách
    def _budget_refresh(self):
        self._budget_switch_tab(self._budget_tab.get())

    # Trả về chuỗi tháng định dạng năm-tháng (YYYY-MM)
    def _get_db_month(self, ui_month):
        if '/' in ui_month:
            m, y = ui_month.split('/')
            return f"{y}-{m}"
        return ui_month

    # ── TAB 1: HẠN MỨC ──────────────────────────────────────────────────────

    # Vẽ nội dung của tab hạn mức chi tiêu
    @safe_execution("Lỗi kết xuất Tab hạn mức")
    def _render_budget_tab(self, parent):
        month = self._budget_month.get()
        db_month = self._get_db_month(month)

        # Khung nhập thêm hạn mức
        form = ctk.CTkFrame(parent, fg_color=PANEL_BG, corner_radius=10)
        form.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(form, text="ĐẶT HẠN MỨC THÁNG", font=FONT_LABEL, text_color=TEXT_MUTED).pack(anchor="w", padx=14, pady=(10, 4))

        row1 = ctk.CTkFrame(form, fg_color="transparent")
        row1.pack(fill="x", padx=14, pady=(0, 10))

        cats = self.main_app._get_categories()
        self._bud_cat_var = tk.StringVar(value=cats[0] if cats else "")
        cat_opt = ctk.CTkOptionMenu(row1, values=cats, variable=self._bud_cat_var, width=200, height=36, font=FONT_MAIN)
        cat_opt.pack(side="left", padx=(0, 8))

        self._bud_limit_entry = ctk.CTkEntry(row1, placeholder_text="Số tiền hạn mức", width=200, height=36, font=FONT_AMOUNT)
        self._bud_limit_entry.pack(side="left", padx=(0, 8))
        self._bud_limit_entry.bind("<KeyRelease>", self._format_budget_amount)

        ctk.CTkButton(row1, text="Lưu hạn mức", fg_color=ACCENT_BLUE, height=36, width=120,
                    font=FONT_BUTTON, command=lambda: self._save_budget(month)).pack(side="left", padx=(0, 8))

        ctk.CTkButton(row1, text="Copy tháng trước", fg_color=PANEL_BG_HOVER, height=36, width=140,
                    font=FONT_BUTTON, command=lambda: self._copy_last_month(month)).pack(side="left")

        # Bảng hiển thị tình hình sử dụng ngân sách
        self._render_usage_table(parent, db_month)

    # Định dạng tự động số tiền nhập vào hạn mức ngân sách
    def _format_budget_amount(self, event):
        if event.keysym in ('Left', 'Right', 'Home', 'End'): return
        content = self._bud_limit_entry.get().replace(',', '')
        if not content: return
        try:
            formatted = "{:,}".format(int(content))
            idx = self._bud_limit_entry.index("insert")
            old_len = len(self._bud_limit_entry.get())
            self._bud_limit_entry.delete(0, 'end')
            self._bud_limit_entry.insert(0, formatted)
            new_len = len(self._bud_limit_entry.get())
            self._bud_limit_entry.icursor(idx + (new_len - old_len))
        except ValueError:
            pass

    # Lưu thông tin hạn mức xuống CSDL
    @safe_execution("Lỗi lưu hạn mức ngân sách")
    def _save_budget(self, month):
        if not self.controller: return
        db_month = self._get_db_month(month)
        cat = self._bud_cat_var.get()
        amt_str = self._bud_limit_entry.get().replace(',', '')
        try:
            amt = float(amt_str)
            if amt <= 0: raise ValueError
        except ValueError:
            logger.warning(f"Dữ liệu hạn mức ngân sách không hợp lệ: '{amt_str}'")
            self.show_error("Lỗi", "Hạn mức phải là số > 0")
            return

        logger.info(f"Yêu cầu lưu hạn mức ngân sách: cat='{cat}', month='{db_month}', amount={amt}")
        result = self.controller.set_budget(cat, db_month, amt, overwrite=False)
        if result['status'] == 'exists':
            old_fmt = f"{result['old_limit']:,.0f} đ"
            new_fmt = f"{amt:,.0f} đ"
            if mb.askyesno("Ghi đè?",
                        f"Danh mục '{cat}' đã có hạn mức {old_fmt}.\nGhi đè bằng {new_fmt}?",
                        parent=self, icon="warning"):
                self.controller.set_budget(cat, db_month, amt, overwrite=True)
                self.show_message("OK", f"Đã cập nhật hạn mức {cat}: {new_fmt}")
        elif result['status'] in ('created', 'updated'):
            self.show_message("OK", f"Đã lưu hạn mức {cat}: {amt:,.0f} đ")

        self._bud_limit_entry.delete(0, 'end')
        self._budget_refresh()

    # Sao chép các cấu hình ngân sách từ tháng trước sang tháng hiện tại
    @safe_execution("Lỗi sao chép hạn mức")
    def _copy_last_month(self, month):
        if not self.controller: return
        db_month = self._get_db_month(month)
        logger.info(f"Yêu cầu sao chép hạn mức từ tháng trước sang tháng {db_month}")
        count = self.controller.copy_budget_from_last_month(db_month)
        if count > 0:
            self.show_message("OK", f"Đã copy {count} hạn mức từ tháng trước")
        else:
            self.show_error("Thông báo", "Không có hạn mức tháng trước để copy")
        self._budget_refresh()

    # Hiển thị bảng so sánh thực tế sử dụng ngân sách
    @safe_execution("Lỗi kết xuất bảng sử dụng ngân sách")
    def _render_usage_table(self, parent, month):
        usage = self.controller.get_usage(month) if self.controller else []

        # Tiêu đề bảng
        thead = ctk.CTkFrame(parent, fg_color=PANEL_BG, corner_radius=8, height=34)
        thead.pack(fill="x", padx=16, pady=(0, 2))
        thead.pack_propagate(False)
        for txt, w, anchor in [("Danh mục", 180, "w"), ("Hạn mức", 130, "e"),
                                ("Đã dùng", 130, "e"), ("Còn lại", 130, "e"),
                                ("%", 60, "center"), ("Trạng thái", 130, "w")]:
            ctk.CTkLabel(thead, text=txt, width=w, anchor=anchor,
                         font=FONT_TABLE_HEADER, text_color=TEXT_MUTED).pack(side="left", padx=5)

        scroll = ctk.CTkScrollableFrame(parent, fg_color=BG_COLOR)
        scroll.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        if not usage:
            ctk.CTkLabel(scroll, text="Chưa có hạn mức nào trong tháng này",
                         font=FONT_MAIN, text_color=TEXT_MUTED).pack(pady=30)
            return

        total_limit = total_spent = total_remaining = 0
        for row in usage:
            pct = row['pct']
            color = ACCENT_RED if pct >= 100 else (ACCENT_AMBER if pct >= 80 else ACCENT_GREEN)
            remaining_color = ACCENT_RED if row['remaining'] < 0 else TEXT_MAIN

            r = ctk.CTkFrame(scroll, fg_color="transparent", height=38)
            r.pack(fill="x")
            r.pack_propagate(False)
            sep = tk.Frame(scroll, bg=BORDER_COLOR, height=1)
            sep.pack(fill="x", padx=4)

            ctk.CTkLabel(r, text=row['category'], width=180, anchor="w", font=FONT_MAIN).pack(side="left", padx=5)
            ctk.CTkLabel(r, text=f"{row['limit']:,.0f} đ", width=130, anchor="e", font=FONT_MAIN, text_color=TEXT_MUTED).pack(side="left", padx=5)
            ctk.CTkLabel(r, text=f"{row['spent']:,.0f} đ", width=130, anchor="e", font=FONT_MAIN, text_color=color).pack(side="left", padx=5)
            ctk.CTkLabel(r, text=f"{row['remaining']:,.0f} đ", width=130, anchor="e", font=FONT_MAIN, text_color=remaining_color).pack(side="left", padx=5)

            # Phần trăm thanh tiến trình sử dụng ngân sách
            pf = ctk.CTkFrame(r, width=60, fg_color="transparent")
            pf.pack(side="left", padx=5)
            pf.pack_propagate(False)
            ctk.CTkLabel(pf, text=f"{min(pct,999):.0f}%", font=FONT_MAIN, text_color=color, anchor="center").pack(expand=True)

            ctk.CTkLabel(r, text=row['status'], width=130, anchor="w", font=FONT_MAIN, text_color=color).pack(side="left", padx=5)

            total_limit += row['limit']
            total_spent += row['spent']
            total_remaining += row['remaining']

        # Dòng tổng cộng ngân sách của tháng
        tk.Frame(scroll, bg=BORDER_COLOR, height=2).pack(fill="x", padx=4, pady=4)
        tot = ctk.CTkFrame(scroll, fg_color="transparent", height=36)
        tot.pack(fill="x")
        tot.pack_propagate(False)
        tot_pct = (total_spent / total_limit * 100) if total_limit else 0
        tot_color = ACCENT_RED if total_remaining < 0 else ACCENT_GREEN
        ctk.CTkLabel(tot, text="TỔNG", width=180, anchor="w", font=FONT_BUTTON, text_color=TEXT_MAIN).pack(side="left", padx=5)
        ctk.CTkLabel(tot, text=f"{total_limit:,.0f} đ", width=130, anchor="e", font=FONT_BUTTON, text_color=TEXT_MUTED).pack(side="left", padx=5)
        ctk.CTkLabel(tot, text=f"{total_spent:,.0f} đ", width=130, anchor="e", font=FONT_BUTTON, text_color=ACCENT_RED).pack(side="left", padx=5)
        ctk.CTkLabel(tot, text=f"{total_remaining:,.0f} đ", width=130, anchor="e", font=FONT_BUTTON, text_color=tot_color).pack(side="left", padx=5)
        ctk.CTkLabel(tot, text=f"{tot_pct:.0f}%", width=60, anchor="center", font=FONT_BUTTON, text_color=tot_color).pack(side="left", padx=5)

    # ── TAB 2: CẢNH BÁO ─────────────────────────────────────────────────────

    # Kết xuất giao diện của Tab Cảnh báo vượt chi tiêu
    @safe_execution("Lỗi kết xuất Tab Cảnh báo")
    def _render_alerts_tab(self, parent):
        month = self._budget_month.get()
        db_month = self._get_db_month(month)
        alerts = self.controller.check_alerts(db_month) if self.controller else []

        card = ctk.CTkFrame(parent, fg_color=PANEL_BG, corner_radius=12)
        card.pack(fill="x", padx=16, pady=12)

        hdr_txt = f" CẢNH BÁO – Tháng {month}"
        ctk.CTkLabel(card, text=hdr_txt, image=self.icons.get('alert'), compound="left", font=FONT_TITLE, text_color=TEXT_MAIN).pack(anchor="w", padx=16, pady=(12, 4))

        sep = tk.Frame(card, bg=BORDER_COLOR, height=1)
        sep.pack(fill="x", padx=16)

        scroll = ctk.CTkScrollableFrame(parent, fg_color=BG_COLOR)
        scroll.pack(fill="both", expand=True, padx=16, pady=8)

        if not alerts:
            ctk.CTkLabel(scroll, text=" Tất cả danh mục đều an toàn trong tháng này!", image=self.icons.get('safe'), compound="left",
                         font=FONT_TEXT_LARGE, text_color=ACCENT_GREEN).pack(pady=40)
            return

        for a in alerts:
            pct = a['pct']
            if pct >= 100:
                icon_txt = " VƯỢT HẠN"
                icon_img = self.icons.get('danger')
                color = ACCENT_RED
                detail = f"→ Vượt {abs(a['remaining']):,.0f} ₫ so với hạn mức"
            else:
                icon_txt = " SẮP VƯỢT"
                icon_img = self.icons.get('warning')
                color = ACCENT_AMBER
                detail = f"→ Còn lại {a['remaining']:,.0f} ₫"

            row = ctk.CTkFrame(scroll, fg_color=PANEL_BG, corner_radius=8)
            row.pack(fill="x", pady=4)

            top = ctk.CTkFrame(row, fg_color="transparent")
            top.pack(fill="x", padx=14, pady=(10, 2))
            ctk.CTkLabel(top, text=f"{icon_txt}  [{a['category']}]: {pct:.1f}%", image=icon_img, compound="left",
                         font=FONT_BUTTON, text_color=color).pack(side="left")

            ctk.CTkLabel(row, text=detail, font=FONT_MAIN, text_color=TEXT_MUTED).pack(anchor="w", padx=28, pady=(0, 10))

            # Thanh tiến trình mini cảnh báo hạn mức
            bar_frame = ctk.CTkFrame(row, fg_color="transparent")
            bar_frame.pack(fill="x", padx=14, pady=(0, 10))
            prog = ctk.CTkProgressBar(bar_frame, height=8, corner_radius=4,
                                      fg_color=BORDER_COLOR, progress_color=color)
            prog.pack(fill="x")
            prog.set(min(pct / 100, 1.0))

        ctk.CTkButton(scroll, text="Kiểm tra lại", fg_color=ACCENT_BLUE, height=36,
                      font=FONT_BUTTON, command=self._budget_refresh).pack(pady=12)

    # ── TAB 3: TIẾT KIỆM ────────────────────────────────────────────────────

    # Kết xuất giao diện cho Tab quản lý mục tiêu tiết kiệm
    @safe_execution("Lỗi kết xuất Tab Tiết kiệm")
    def _render_savings_tab(self, parent):
        month = self._budget_month.get()
        db_month = self._get_db_month(month)
        progress = self.controller.get_savings_progress(db_month) if self.controller else {}

        # Khung nhập thông tin mục tiêu tiết kiệm
        form = ctk.CTkFrame(parent, fg_color=PANEL_BG, corner_radius=10)
        form.pack(fill="x", padx=16, pady=12)
        ctk.CTkLabel(form, text="MỤC TIÊU TIẾT KIỆM THÁNG", font=FONT_LABEL, text_color=TEXT_MUTED).pack(anchor="w", padx=14, pady=(10, 4))
        frow = ctk.CTkFrame(form, fg_color="transparent")
        frow.pack(fill="x", padx=14, pady=(0, 12))

        self._sav_entry = ctk.CTkEntry(frow, placeholder_text="Nhập mục tiêu tiết kiệm", width=240, height=36, font=FONT_AMOUNT)
        self._sav_entry.pack(side="left", padx=(0, 8))
        self._sav_entry.bind("<KeyRelease>", self._format_savings_amount)

        current_goal = progress.get('goal', 0)
        if current_goal > 0:
            self._sav_entry.insert(0, f"{current_goal:,.0f}")

        ctk.CTkButton(frow, text="Lưu mục tiêu", fg_color=ACCENT_BLUE, height=36, width=130,
                      font=FONT_BUTTON, command=lambda: self._save_savings_goal(month)).pack(side="left")

        # Hiển thị biểu đồ tiến độ tiết kiệm
        if progress:
            card = ctk.CTkFrame(parent, fg_color=PANEL_BG, corner_radius=12)
            card.pack(fill="x", padx=16, pady=4)

            status = progress.get('status', '')
            if '🎉' in status or 'Đạt' in status: status_color = ACCENT_GREEN
            elif '❌' in status or 'vượt' in status: status_color = ACCENT_RED
            elif '📈' in status or 'còn' in status: status_color = ACCENT_AMBER
            else: status_color = TEXT_MUTED

            ctk.CTkLabel(card, text=f" TIẾN ĐỘ TIẾT KIỆM – Tháng {month}", image=self.icons.get('savings'), compound="left",
                         font=FONT_TITLE, text_color=TEXT_MAIN).pack(anchor="w", padx=16, pady=(12, 4))
            tk.Frame(card, bg=BORDER_COLOR, height=1).pack(fill="x", padx=16)

            rows_data = [
                ("Tổng thu", f"{progress.get('total_income', 0):,.0f} ₫", ACCENT_GREEN),
                ("Tổng chi", f"{progress.get('total_expense', 0):,.0f} ₫", ACCENT_RED),
                ("Tiết kiệm thực", f"{progress.get('actual_saving', 0):,.0f} ₫", TEXT_MAIN),
                ("Mục tiêu", f"{progress.get('goal', 0):,.0f} ₫", TEXT_MUTED),
            ]
            for label, value, color in rows_data:
                r = ctk.CTkFrame(card, fg_color="transparent")
                r.pack(fill="x", padx=16, pady=3)
                ctk.CTkLabel(r, text=label, font=FONT_MAIN, text_color=TEXT_MUTED, width=180, anchor="w").pack(side="left")
                ctk.CTkLabel(r, text=value, font=FONT_AMOUNT, text_color=color).pack(side="left")

            tk.Frame(card, bg=BORDER_COLOR, height=1).pack(fill="x", padx=16, pady=6)

            # Dòng trạng thái tiết kiệm thực tế đạt được so với mục tiêu
            goal = progress.get('goal', 0)
            actual = progress.get('actual_saving', 0)
            pct = progress.get('pct_achieved', 0)
            icon_img = None
            if goal > 0 and actual >= goal:
                status_txt = f" Đạt mục tiêu! ({pct:.1f}% — vượt {progress.get('gap', 0):,.0f} ₫)"
                icon_img = self.icons.get('success')
            elif goal > 0 and actual > 0:
                status_txt = f" {pct:.1f}% — còn thiếu {abs(progress.get('gap', 0)):,.0f} ₫"
                icon_img = self.icons.get('stats')
            elif actual <= 0:
                status_txt = " Chi vượt thu — không đạt mục tiêu"
                icon_img = self.icons.get('error')
            else:
                status_txt = " Chưa đặt mục tiêu tiết kiệm"
                icon_img = self.icons.get('warning')

            ctk.CTkLabel(card, text=status_txt, image=icon_img, compound="left", font=FONT_BUTTON, text_color=status_color).pack(anchor="w", padx=16, pady=(0, 8))

            # Thanh tiến trình biểu diễn phần trăm mục tiêu tiết kiệm
            if goal > 0:
                bar_frame = ctk.CTkFrame(card, fg_color="transparent")
                bar_frame.pack(fill="x", padx=16, pady=(0, 14))
                prog = ctk.CTkProgressBar(bar_frame, height=12, corner_radius=6,
                                          fg_color=BORDER_COLOR, progress_color=status_color)
                prog.pack(fill="x")
                prog.set(min(max(actual / goal, 0), 1.0))

    # Định dạng tự động số tiền khi nhập mục tiêu tiết kiệm
    def _format_savings_amount(self, event):
        if event.keysym in ('Left', 'Right', 'Home', 'End'): return
        content = self._sav_entry.get().replace(',', '')
        if not content: return
        try:
            formatted = "{:,}".format(int(content))
            idx = self._sav_entry.index("insert")
            old_len = len(self._sav_entry.get())
            self._sav_entry.delete(0, 'end')
            self._sav_entry.insert(0, formatted)
            new_len = len(self._sav_entry.get())
            self._sav_entry.icursor(idx + (new_len - old_len))
        except ValueError:
            pass

    # Lưu thông tin mục tiêu tiết kiệm tháng vào CSDL
    @safe_execution("Lỗi lưu mục tiêu tiết kiệm")
    def _save_savings_goal(self, month):
        if not self.controller: return
        db_month = self._get_db_month(month)
        amt_str = self._sav_entry.get().replace(',', '')
        try:
            amt = float(amt_str)
            if amt < 0: raise ValueError
        except ValueError:
            logger.warning(f"Dữ liệu mục tiêu tiết kiệm không hợp lệ: '{amt_str}'")
            self.show_error("Lỗi", "Mục tiêu phải là số >= 0")
            return
        logger.info(f"Yêu cầu lưu mục tiêu tiết kiệm: month='{db_month}', amount={amt}")
        self.controller.set_savings_goal(db_month, amt)
        self.show_message("OK", f"Đã lưu mục tiêu tiết kiệm: {amt:,.0f} ₫")
        self._budget_refresh()

# ==========================================
# Tên file: budget_dialog.py (nằm trong thư mục views/dialogs)
# Danh sách lớp và chức năng OOP:
# Lớp: BudgetWindow
# - Chức năng: Cửa sổ quản lý độc lập (CTkToplevel) cung cấp giao diện lập hạn mức ngân sách chi tiêu, kiểm soát cảnh báo an toàn và theo dõi tiến độ mục tiêu tiết kiệm hàng tháng.
# Khái niệm OOP sử dụng:
# - Tính kế thừa (Inheritance): BudgetWindow kế thừa ctk.CTkToplevel để hoạt động như một cửa sổ độc lập trồi lên trên cửa sổ chính (MainWindow).
# - Tính đóng gói (Encapsulation): Che giấu toàn bộ các thuật toán kết xuất các tab giao diện (_render_budget_tab, _render_alerts_tab, _render_savings_tab), các hàm tự động định dạng số tiền nhập vào (_format_budget_amount) và quản lý chặt chẽ trạng thái các tab bên trong lớp.
# - Giao tiếp đối tượng (Object Collaboration): Liên kết và gọi trực tiếp các phương thức nghiệp vụ từ đối tượng controller nhận được (như get_usage, set_budget, check_alerts), đồng thời tận dụng giao diện hiển thị thông báo của đối tượng master (MainWindow).
# ==========================================
