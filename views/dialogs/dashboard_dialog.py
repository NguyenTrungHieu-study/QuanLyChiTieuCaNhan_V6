# Nhập các thư viện cần thiết cho việc vẽ biểu đồ
import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from views.styles import (
    BG_COLOR, TEXT_MAIN, TEXT_MUTED, ACCENT_BLUE, ACCENT_GREEN, ACCENT_RED, ACCENT_AMBER
)
from views.decorators import safe_execution
from utils.logger import logger

# Khai báo lớp DashboardWindow hiển thị giao diện phân tích biểu đồ thống kê
class DashboardWindow(ctk.CTkToplevel):
    # Khởi tạo cửa sổ thống kê
    def __init__(self, master, controller, **kwargs):
        """
        Cửa sổ thống kê phân tích trực quan hóa dữ liệu chi tiêu.
        """
        super().__init__(master, **kwargs)
        self.title("Thống kê")
        self.geometry("900x500")
        self.transient(master)
        self.configure(fg_color=BG_COLOR)
        
        # Căn giữa cửa sổ so với cửa sổ cha
        self.update_idletasks()
        x = master.winfo_x() + (master.winfo_width() // 2) - (900 // 2)
        y = master.winfo_y() + (master.winfo_height() // 2) - (500 // 2)
        self.geometry(f"+{x}+{y}")
        
        self.controller = controller
        
        plt.style.use('dark_background')
        self.figure, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(10, 4))
        self.figure.patch.set_facecolor(BG_COLOR)
        
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
            
    # Cập nhật và vẽ lại biểu đồ hình tròn và biểu đồ đường
    @safe_execution("Lỗi vẽ biểu đồ thống kê")
    def update_charts(self, category_data, trend_data):
        """
        Xóa các nét vẽ cũ và thực hiện vẽ lại biểu đồ tròn cơ cấu chi tiêu cùng biểu đồ đường xu hướng chi tiêu thực tế/dự báo.
        """
        logger.info("Cập nhật dữ liệu và vẽ lại các biểu đồ thống kê.")
        self.ax1.clear()
        self.ax2.clear()
        
        if not category_data.empty:
            self.ax1.pie(category_data['amount'], labels=category_data['category'], autopct='%1.1f%%', startangle=140, colors=[ACCENT_BLUE, ACCENT_GREEN, ACCENT_RED, ACCENT_AMBER, '#8B5CF6', '#EC4899'])
            self.ax1.set_title("Cơ cấu Chi tiêu", color=TEXT_MAIN)
        else:
            self.ax1.set_title("Chưa có dữ liệu Chi tiêu", color=TEXT_MUTED)
            
        if not trend_data.empty:
            self.ax2.plot(trend_data['date'], trend_data['amount'], marker='o', label="Thực tế", color=ACCENT_BLUE)
            if 'moving_avg' in trend_data.columns and not trend_data['moving_avg'].isna().all():
                self.ax2.plot(trend_data['date'], trend_data['moving_avg'], linestyle='--', color=ACCENT_RED, label="Dự báo (MA)")
            
            self.ax2.set_title("Xu hướng & Dự báo", color=TEXT_MAIN)
            self.ax2.tick_params(axis='x', rotation=45, colors=TEXT_MUTED)
            self.ax2.tick_params(axis='y', colors=TEXT_MUTED)
            self.ax2.legend()
        else:
            self.ax2.set_title("Chưa có dữ liệu Thời gian", color=TEXT_MUTED)
            
        self.figure.tight_layout()
        self.canvas.draw()

# ==========================================
# Tên file: dashboard_dialog.py (nằm trong thư mục views/dialogs)
# Danh sách lớp và chức năng OOP:
# Lớp: DashboardWindow
# - Chức năng: Cửa sổ phân tích thống kê độc lập (CTkToplevel) tích hợp thư viện vẽ biểu đồ Matplotlib để hiển thị cơ cấu chi tiêu dạng hình tròn và xu hướng chi tiêu kèm đường dự báo trung bình động (MA) dạng hình đường.
# Khái niệm OOP sử dụng:
# - Tính kế thừa (Inheritance): DashboardWindow kế thừa ctk.CTkToplevel để mở rộng giao diện thành một cửa sổ con hiển thị biểu đồ trực quan riêng biệt.
# - Thiết kế đóng gói tích hợp (Aggregation/Encapsulation): Đóng gói đối tượng đồ họa figure, các trục biểu đồ ax1, ax2 và đối tượng canvas hiển thị của Matplotlib trong thuộc tính lớp. Che giấu toàn bộ logic dựng hình, chia khung và cấu hình phông chữ/màu sắc biểu đồ tối.
# - Đa hình dữ liệu & Phối hợp đối tượng (Object Collaboration): Nhận dữ liệu dưới dạng các đối tượng DataFrame từ Controller và thực thi phương thức update_charts để vẽ lại động nội dung biểu đồ một cách linh hoạt.
# ==========================================
