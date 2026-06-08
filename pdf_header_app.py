import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import fitz
import os


class PDFHeaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Header Adder")
        self.root.geometry("600x400")
        
        # Header image path
        self.header_image_path = "1.png"
        
        # Create UI
        self.create_widgets()
        
    def create_widgets(self):
        # Title
        title_label = tk.Label(
            self.root, 
            text="PDF Header Adder", 
            font=("Arial", 18, "bold"),
            pady=20
        )
        title_label.pack()
        
        # Instructions
        instruction_frame = tk.Frame(self.root, padx=20)
        instruction_frame.pack(fill="x")
        
        instructions = [
            "1. Select PDF files to add header",
            "2. The header image (1.png) will be added to the first page",
            "3. Modified PDFs will be saved with '_header' suffix"
        ]
        
        for instruction in instructions:
            label = tk.Label(instruction_frame, text=instruction, anchor="w")
            label.pack(fill="x")
        
        # Button frame
        button_frame = tk.Frame(self.root, pady=30)
        button_frame.pack()
        
        # Select PDFs button
        select_btn = tk.Button(
            button_frame,
            text="Select PDF Files",
            command=self.select_pdfs,
            font=("Arial", 12),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        select_btn.pack(pady=10)
        
        # Status label
        self.status_label = tk.Label(
            self.root, 
            text="Ready", 
            font=("Arial", 10),
            fg="gray"
        )
        self.status_label.pack(pady=10)
        
        # Progress label
        self.progress_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 9),
            fg="blue"
        )
        self.progress_label.pack()
        
    def select_pdfs(self):
        files = filedialog.askopenfilenames(
            title="Select PDF Files",
            filetypes=[("PDF Files", "*.pdf")]
        )
        
        if not files:
            return
        
        self.status_label.config(text=f"Processing {len(files)} file(s)...")
        self.root.update()
        
        success_count = 0
        error_count = 0
        
        for i, pdf_path in enumerate(files, 1):
            try:
                self.progress_label.config(text=f"Processing: {os.path.basename(pdf_path)} ({i}/{len(files)})")
                self.root.update()
                
                self.add_header_to_pdf(pdf_path)
                success_count += 1
                
            except Exception as e:
                error_count += 1
                print(f"Error processing {pdf_path}: {str(e)}")
        
        # Show results
        result_msg = f"Completed!\n\nSuccessfully processed: {success_count}\nErrors: {error_count}"
        messagebox.showinfo("Result", result_msg)
        
        self.status_label.config(text="Ready")
        self.progress_label.config(text="")
        
    def add_header_to_pdf(self, pdf_path):
        """Add header image to the first page of PDF"""
        
        # Open the PDF
        doc = fitz.open(pdf_path)
        
        if len(doc) == 0:
            raise ValueError("PDF is empty")
        
        # Get the first page
        page = doc[0]
        
        # Load header image and scale to page width (pixels -> PDF points)
        header_img = Image.open(self.header_image_path)
        img_width, img_height = header_img.size
        
        page_width = page.rect.width
        scale = page_width / img_width
        target_width = page_width
        target_height = img_height * scale
        
        img_rect = fitz.Rect(0, 0, target_width, target_height)
        page.insert_image(img_rect, filename=self.header_image_path)
        
        # Generate output filename
        dir_name = os.path.dirname(pdf_path)
        base_name = os.path.basename(pdf_path)
        name_without_ext = os.path.splitext(base_name)[0]
        output_filename = f"{name_without_ext}_header.pdf"
        output_path = os.path.join(dir_name, output_filename)
        
        # Save the modified PDF
        doc.save(output_path)
        doc.close()
        
        print(f"Saved: {output_path}")


def main():
    root = tk.Tk()
    app = PDFHeaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()