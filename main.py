import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw
import math


class ImageProcessor:
    def __init__(self, root):
        self.root = root
        self.root.title("Обработка изображений - Tkinter Edition")
        self.root.geometry("1000x700")

        self.image1 = None
        self.image2 = None

        self.init_ui()

    def init_ui(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        left_frame = ttk.Frame(main_frame, width=300)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        left_frame.pack_propagate(False)

        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.create_controls(left_frame)
        self.create_image_areas(right_frame)

    def create_controls(self, parent):
        triangle_frame = ttk.LabelFrame(parent, text="Параметры треугольника", padding=5)
        triangle_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(triangle_frame, text="Размер:").grid(row=0, column=0, sticky=tk.W)
        self.edit_size = ttk.Entry(triangle_frame, width=10)
        self.edit_size.insert(0, "100")
        self.edit_size.grid(row=0, column=1, padx=(5, 0))

        ttk.Label(triangle_frame, text="Dst X:").grid(row=1, column=0, sticky=tk.W)
        self.edit_dst_x = ttk.Entry(triangle_frame, width=10)
        self.edit_dst_x.insert(0, "10")
        self.edit_dst_x.grid(row=1, column=1, padx=(5, 0))

        ttk.Label(triangle_frame, text="Dst Y:").grid(row=2, column=0, sticky=tk.W)
        self.edit_dst_y = ttk.Entry(triangle_frame, width=10)
        self.edit_dst_y.insert(0, "10")
        self.edit_dst_y.grid(row=2, column=1, padx=(5, 0))

        size_frame = ttk.LabelFrame(parent, text="Размер изображения", padding=5)
        size_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(size_frame, text="Width:").grid(row=0, column=0, sticky=tk.W)
        self.edit_width = ttk.Entry(size_frame, width=10)
        self.edit_width.insert(0, "300")
        self.edit_width.grid(row=0, column=1, padx=(5, 0))

        ttk.Label(size_frame, text="Height:").grid(row=1, column=0, sticky=tk.W)
        self.edit_height = ttk.Entry(size_frame, width=10)
        self.edit_height.insert(0, "300")
        self.edit_height.grid(row=1, column=1, padx=(5, 0))

        buttons_frame = ttk.Frame(parent)
        buttons_frame.pack(fill=tk.X, pady=(0, 5))

        self.btn_create = ttk.Button(buttons_frame, text="Создать", command=self.create_image)
        self.btn_create.pack(fill=tk.X, pady=2)

        self.btn_open = ttk.Button(buttons_frame, text="Открыть", command=self.open_image)
        self.btn_open.pack(fill=tk.X, pady=2)

        self.btn_transfer = ttk.Button(buttons_frame, text="Перенести треугольник", command=self.transfer_area)
        self.btn_transfer.pack(fill=tk.X, pady=2)

        self.btn_coords = ttk.Button(buttons_frame, text="Координаты", command=self.draw_coordinates)
        self.btn_coords.pack(fill=tk.X, pady=2)

        self.btn_graph = ttk.Button(buttons_frame, text="2^x", command=self.draw_graph)
        self.btn_graph.pack(fill=tk.X, pady=2)

        self.btn_save = ttk.Button(buttons_frame, text="Сохранить", command=self.save_image)
        self.btn_save.pack(fill=tk.X, pady=2)

        self.btn_save_ppm = ttk.Button(buttons_frame, text="Сохранить в формате PPM (ASCII)", command=self.save_image_ppm)
        self.btn_save_ppm.pack(fill=tk.X, pady=2)

    def create_image_areas(self, parent):
        image1_frame = ttk.LabelFrame(parent, text="Новое изображение", padding=5)
        image1_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))

        self.canvas1 = tk.Canvas(image1_frame, width=400, height=300, bg="white", relief=tk.SUNKEN, bd=1)
        self.canvas1.pack()
        self.canvas1.create_text(200, 150, text="Нет изображения", fill="gray")

        image2_frame = ttk.LabelFrame(parent, text="Исходное изображение", padding=5)
        image2_frame.pack(fill=tk.BOTH, expand=True)

        self.canvas2 = tk.Canvas(image2_frame, width=400, height=300, bg="white", relief=tk.SUNKEN, bd=1)
        self.canvas2.pack()
        self.canvas2.create_text(200, 150, text="Нет изображения", fill="gray")

    def create_image(self):
        try:
            width = int(self.edit_width.get())
            height = int(self.edit_height.get())

            if width <= 0 or height <= 0:
                messagebox.showerror("Ошибка", "Недопустимые размеры нового изображения")
                return

            self.image1 = Image.new("RGB", (width, height), (255, 255, 255))
            self.update_image_display()

        except ValueError:
            messagebox.showerror("Ошибка", "Недопустимые размеры нового изображения")

    def open_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")]
        )

        if file_path:
            try:
                self.image2 = Image.open(file_path).convert("RGB")
                self.update_image2_display()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Невозможно открыть изображение: {str(e)}")

    def is_point_in_triangle(self, px, py, vertices):
        x1, y1 = vertices[0]
        x2, y2 = vertices[1]
        x3, y3 = vertices[2]

        denominator = ((y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3))
        if denominator == 0:
            return False

        a = ((y2 - y3) * (px - x3) + (x3 - x2) * (py - y3)) / denominator
        b = ((y3 - y1) * (px - x3) + (x1 - x3) * (py - y3)) / denominator
        c = 1 - a - b

        return 0 <= a <= 1 and 0 <= b <= 1 and 0 <= c <= 1

    def is_point_on_edge(self, px, py, vertices, tolerance=1.0):
        for i in range(3):
            x1, y1 = vertices[i]
            x2, y2 = vertices[(i + 1) % 3]

            line_length = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
            if line_length == 0:
                continue

            distance = abs((y2 - y1) * px - (x2 - x1) * py + x2 * y1 - y2 * x1) / line_length

            dot1 = (px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)
            dot2 = (px - x2) * (x1 - x2) + (py - y2) * (y1 - y2)

            if distance <= tolerance and dot1 >= 0 and dot2 >= 0:
                return True
        return False

    def get_triangle_vertices(self, size):
        if self.image2 is None:
            return [(150, 150), (150 - int(size), 150), (150, 150 + int(size))]

        h = self.image2.height
        w = self.image2.width

        s = max(0, int(size))
        s = min(s, w // 2 - 11, h // 2 - 11)

        inter_x = w // 2
        inter_y = h // 2

        right_angle = (inter_x, inter_y)
        left_point = (inter_x - s, inter_y)
        bottom_point = (inter_x, inter_y + s)

        vertices = [right_angle, left_point, bottom_point]
        return vertices

    def get_triangle_vertices_new_image(self, size, dx=0, dy=0):
        s = max(0, int(size))
        if dx == 0 and dy == 0 and self.image1 is not None:
            dx = self.image1.width // 2
            dy = self.image1.height // 2

        right_angle = (dx, dy)
        left_point = (dx - s, dy)
        bottom_point = (dx, dy + s)

        vertices = [right_angle, left_point, bottom_point]
        return vertices

    def transfer_area(self):
        if self.image1 is None or self.image2 is None:
            messagebox.showerror("Ошибка", "Оба изображения должны быть загружены")
            return

        try:
            size = int(self.edit_size.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Недопустимый размер треугольника")
            return

        vertices_src = self.get_triangle_vertices(size)

        try:
            dst_x = int(self.edit_dst_x.get())
            dst_y = int(self.edit_dst_y.get())
        except Exception:
            messagebox.showerror("Ошибка", "Недопустимые координаты назначения")
            return

        vertices_dst = self.get_triangle_vertices_new_image(size, dx=dst_x, dy=dst_y)

        draw = ImageDraw.Draw(self.image1)
        pixels2 = self.image2.load()

        src_points = list(vertices_src)
        dst_points = list(vertices_dst)

        for py in range(self.image1.height):
            for px in range(self.image1.width):
                if self.is_point_in_triangle(px, py, dst_points):
                    x1, y1 = dst_points[0]
                    x2, y2 = dst_points[1]
                    x3, y3 = dst_points[2]

                    denominator = ((y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3))
                    if denominator == 0:
                        continue

                    lambda1 = ((y2 - y3) * (px - x3) + (x3 - x2) * (py - y3)) / denominator
                    lambda2 = ((y3 - y1) * (px - x3) + (x1 - x3) * (py - y3)) / denominator
                    lambda3 = 1 - lambda1 - lambda2

                    src_x1, src_y1 = src_points[0]
                    src_x2, src_y2 = src_points[1]
                    src_x3, src_y3 = src_points[2]

                    src_x = int(lambda1 * src_x1 + lambda2 * src_x2 + lambda3 * src_x3)
                    src_y = int(lambda1 * src_y1 + lambda2 * src_y2 + lambda3 * src_y3)

                    if (0 <= src_x < self.image2.width and
                            0 <= src_y < self.image2.height):
                        color = pixels2[src_x, src_y]
                        draw.point((px, py), fill=color)
                    else:
                        draw.point((px, py), fill=(0, 0, 0))
                elif self.is_point_on_edge(px, py, dst_points):
                    draw.point((px, py), fill=(127, 255, 127))

        draw.polygon(vertices_dst, outline=(255, 0, 0))

        self.update_image_display()

    def draw_coordinates(self):
        if self.image1 is None:
            messagebox.showerror("Ошибка", "Создайте новое изображение")
            return

        draw = ImageDraw.Draw(self.image1)
        h = self.image1.height
        w = self.image1.width

        center_x = w // 2
        center_y = h // 2

        draw.line([(center_x, h - 10), (center_x, 10)], fill=(0, 0, 0))
        draw.line([(center_x - 5, 20), (center_x, 10), (center_x + 5, 20)], fill=(0, 0, 0))

        draw.line([(10, center_y), (w - 10, center_y)], fill=(0, 0, 0))
        draw.line([(w - 20, center_y - 5), (w - 10, center_y), (w - 20, center_y + 5)], fill=(0, 0, 0))

        for i in range(0, (h - 40) // 20):
            y_pos1 = center_y - i * 10
            y_pos2 = center_y + i * 10
            draw.line([(center_x - 2, y_pos1), (center_x + 2, y_pos1)], fill=(0, 0, 0))
            draw.line([(center_x - 2, y_pos2), (center_x + 2, y_pos2)], fill=(0, 0, 0))

        for i in range(0, (w - 40) // 10):
            x_pos = 10 + i * 10
            draw.line([(x_pos, center_y - 2), (x_pos, center_y + 2)], fill=(0, 0, 0))

        draw.text((center_x + 5, 5), "Y", fill=(0, 0, 0))
        draw.text((w - 15, center_y - 20), "X", fill=(0, 0, 0))
        draw.text((center_x + 5, center_y + 5), "0", fill=(0, 0, 0))

        self.update_image_display()

    def draw_graph(self):
        if self.image1 is None:
            messagebox.showerror("Ошибка", "Создайте новое изображение")
            return
        self.draw_coordinates()

        draw = ImageDraw.Draw(self.image1)
        h = self.image1.height
        w = self.image1.width
        center_x = w // 2
        center_y = h // 2
        
        units_per_pixel = 0.05 

        y_values = []
        for px in range(0, w):
            x = (px - center_x) * units_per_pixel
            try:
                y = math.pow(2.0, x)
            except OverflowError:
                y = float('inf')
            y_values.append(y)

        finite_vals = [v for v in y_values if math.isfinite(v) and v >= 0]
        if finite_vals:
            y_max = max(finite_vals)
        else:
            y_max = 1.0

        y_max = min(y_max, 1e6)

        available_up = max(10, center_y - 10)
        y_scale = available_up / y_max if y_max > 0 else 1.0

        prev_point = None
        for px, y_value in enumerate(y_values):
            if not math.isfinite(y_value) or y_value < 0:
                prev_point = None
                continue

            py = center_y - int(round(y_value * y_scale))

            if 0 <= py < h:
                current = (px, py)
                if prev_point is not None:
                    draw.line([prev_point, current], fill=(0, 0, 255), width=2)
                prev_point = current
            else:
                prev_point = None


        self.update_image_display()

    def save_image(self):
        if self.image1 is None:
            messagebox.showerror("Ошибка", "Нет нового изображения для сохранения")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("BMP files", "*.bmp")]
        )

        if file_path:
            try:
                self.image1.save(file_path)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Невозможно сохранить изображение: {str(e)}")

    def save_image_ppm(self):
        if self.image1 is None:
            messagebox.showerror("Ошибка", "Нет нового изображения для сохранения")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".ppm",
            filetypes=[("PPM ASCII files", "*.ppm"), ("All files", "*.*")]
        )

        if file_path:
            try:
                img = self.image1.convert("RGB")
                width, height = img.size
                pixels = img.load()

                with open(file_path, "w") as f:
                    f.write("P3\n")
                    f.write(f"{width} {height}\n")
                    f.write("255\n")
                    for y in range(height):
                        row = []
                        for x in range(width):
                            r, g, b = pixels[x, y]
                            row.append(f"{r} {g} {b}")
                        f.write(" ".join(row) + "\n")

                messagebox.showinfo("Успех", f"Изображение сохранено в формате PPM ASCII: {file_path}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Невозможно сохранить изображение в формате PPM: {str(e)}")

    def update_image_display(self):
        if self.image1:
            display_img = self.image1.copy()
            if display_img.width > 400 or display_img.height > 300:
                display_img.thumbnail((400, 300))

            self.photo1 = ImageTk.PhotoImage(display_img)
            self.canvas1.delete("all")
            self.canvas1.create_image(200, 150, image=self.photo1)

    def update_image2_display(self):
        if self.image2:
            display_img = self.image2.copy()
            if display_img.width > 400 or display_img.height > 300:
                display_img.thumbnail((400, 300))

            self.photo2 = ImageTk.PhotoImage(display_img)
            self.canvas2.delete("all")
            self.canvas2.create_image(200, 150, image=self.photo2)


if __name__ == "__main__":
    root = tk.Tk()
    app = ImageProcessor(root)
    root.mainloop()
