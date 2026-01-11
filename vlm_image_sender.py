"""
Simple Desktop UI for Vision Language Model Image Sender
Allows browsing and selecting an image file for processing
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk, scrolledtext
from pathlib import Path
import threading
import requests
import base64
import json
from typing import Optional


class VLMImageSenderUI:
    def __init__(self, root):
        self.root = root
        self.root.title("VLM Image Sender")
        self.root.geometry("900x750")
        
        # API Configuration
        self.api_url = "http://localhost:8080/v1/chat/completions"
        self.selected_image_path: Optional[Path] = None
        self.config_file = Path("vlm_config.json")
        self.image_format = "simple"  # "simple" or "openai"
        
        # Load saved configuration
        self.load_config()
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="Vision Language Model Image Sender",
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=10)
        
        # API URL Configuration
        url_frame = ttk.LabelFrame(main_frame, text="API Configuration", padding="10")
        url_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        url_frame.columnconfigure(1, weight=1)
        
        ttk.Label(url_frame, text="API URL:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.url_entry = ttk.Entry(url_frame, width=50)
        self.url_entry.insert(0, self.api_url)
        self.url_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        
        # Image format selection
        ttk.Label(url_frame, text="Image Format:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.format_var = tk.StringVar(value="simple")
        format_frame = ttk.Frame(url_frame)
        format_frame.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Radiobutton(
            format_frame, 
            text='Simple (vLLM: {"type": "image"})',
            variable=self.format_var,
            value="simple"
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            format_frame, 
            text='OpenAI ({"type": "image_url", "image_url": {...}})',
            variable=self.format_var,
            value="openai"
        ).pack(side=tk.LEFT, padx=5)
        
        # Image Selection
        image_frame = ttk.LabelFrame(main_frame, text="Image Selection", padding="10")
        image_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        image_frame.columnconfigure(1, weight=1)
        
        ttk.Label(image_frame, text="Selected Image:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.image_path_var = tk.StringVar(value="No image selected")
        ttk.Label(image_frame, textvariable=self.image_path_var, foreground="blue").grid(
            row=0, column=1, sticky=tk.W, padx=5
        )
        
        ttk.Button(
            image_frame, 
            text="Browse Image", 
            command=self.browse_image
        ).grid(row=0, column=2, padx=5)
        
        # System Prompt Input
        system_frame = ttk.LabelFrame(main_frame, text="System Prompt", padding="10")
        system_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=5)
        system_frame.columnconfigure(0, weight=1)
        
        self.system_prompt_text = tk.Text(system_frame, height=2, wrap=tk.WORD)
        self.system_prompt_text.insert("1.0", "You are a document conversion assistant. Convert the provided image into structured Markdown format.")
        self.system_prompt_text.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        # User Prompt Input
        prompt_frame = ttk.LabelFrame(main_frame, text="User Prompt", padding="10")
        prompt_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=5)
        prompt_frame.columnconfigure(0, weight=1)
        
        self.prompt_text = tk.Text(prompt_frame, height=3, wrap=tk.WORD)
        self.prompt_text.insert("1.0", "Convert this page to markdown.")
        self.prompt_text.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        # Temperature slider
        temp_frame = ttk.Frame(prompt_frame)
        temp_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=5)
        
        ttk.Label(temp_frame, text="Temperature:").pack(side=tk.LEFT, padx=5)
        self.temperature_var = tk.DoubleVar(value=0.2)
        self.temp_scale = ttk.Scale(
            temp_frame, 
            from_=0.0, 
            to=2.0, 
            variable=self.temperature_var,
            orient=tk.HORIZONTAL,
            length=200
        )
        self.temp_scale.pack(side=tk.LEFT, padx=5)
        self.temp_label = ttk.Label(temp_frame, text="0.20")
        self.temp_label.pack(side=tk.LEFT, padx=5)
        
        # Update label when scale changes
        self.temperature_var.trace_add("write", self.update_temp_label)
        
        # Response Output
        output_frame = ttk.LabelFrame(main_frame, text="API Response", padding="10")
        output_frame.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        
        self.output_text = scrolledtext.ScrolledText(
            output_frame, 
            wrap=tk.WORD, 
            height=12
        )
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Control Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, pady=10)
        
        self.send_button = ttk.Button(
            button_frame, 
            text="Send Image to VLM", 
            command=self.send_image
        )
        self.send_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame, 
            text="Clear Output", 
            command=self.clear_output
        ).pack(side=tk.LEFT, padx=5)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            main_frame, 
            mode='indeterminate',
            variable=self.progress_var
        )
        self.progress_bar.grid(row=7, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=8, column=0, sticky=(tk.W, tk.E))
        
        # Load config values into UI
        self.load_config_to_ui()
        
    def update_temp_label(self, *args):
        """Update temperature label"""
        self.temp_label.config(text=f"{self.temperature_var.get():.2f}")
    
    def load_config(self):
        """Load configuration from file"""
        self.config = {
            "api_url": "http://localhost:8080/v1/chat/completions",
            "system_prompt": "You are a document conversion assistant. Convert the provided image into structured Markdown format.",
            "user_prompt": "Convert this page to markdown.",
            "temperature": 0.2,
            "image_format": "simple"
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    self.config.update(loaded_config)
                    self.api_url = self.config.get("api_url", self.api_url)
                    self.image_format = self.config.get("image_format", "simple")
            except Exception as e:
                print(f"Error loading config: {e}")
    
    def load_config_to_ui(self):
        """Load saved configuration values into UI elements"""
        # Set API URL
        self.url_entry.delete(0, tk.END)
        self.url_entry.insert(0, self.config.get("api_url", ""))
        
        # Set Image Format
        self.format_var.set(self.config.get("image_format", "simple"))
        
        # Set System Prompt
        self.system_prompt_text.delete("1.0", tk.END)
        self.system_prompt_text.insert("1.0", self.config.get("system_prompt", ""))
        
        # Set User Prompt
        self.prompt_text.delete("1.0", tk.END)
        self.prompt_text.insert("1.0", self.config.get("user_prompt", ""))
        
        # Set Temperature
        self.temperature_var.set(self.config.get("temperature", 0.2))
        
        self.status_var.set("Configuration loaded")
    
    def save_config(self):
        """Save current configuration to file"""
        try:
            self.config = {
                "api_url": self.url_entry.get().strip(),
                "image_format": self.format_var.get(),
                "system_prompt": self.system_prompt_text.get("1.0", tk.END).strip(),
                "user_prompt": self.prompt_text.get("1.0", tk.END).strip(),
                "temperature": self.temperature_var.get()
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, indent=2, fp=f)
            
            self.status_var.set(f"Configuration saved to {self.config_file}")
        except Exception as e:
            print(f"Error saving config: {e}")
            self.status_var.set(f"Error saving config: {e}")
        
    def browse_image(self):
        """Browse and select an image file"""
        file_path = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.gif *.bmp *.webp"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.selected_image_path = Path(file_path)
            self.image_path_var.set(str(self.selected_image_path))
            self.log_message(f"Selected image: {self.selected_image_path.name}\n")
    
    def encode_image_to_base64(self, image_path: Path) -> str:
        """Encode image file to base64 string"""
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        return encoded_string
    
    def get_image_mime_type(self, image_path: Path) -> str:
        """Get MIME type based on file extension"""
        extension = image_path.suffix.lower()
        mime_types = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.bmp': 'image/bmp',
            '.webp': 'image/webp'
        }
        return mime_types.get(extension, 'image/jpeg')
    
    def send_image(self):
        """Send the selected image to the VLM API"""
        if not self.selected_image_path:
            messagebox.showwarning("No Image", "Please select an image first!")
            return
        
        if not self.selected_image_path.exists():
            messagebox.showerror("Error", "Selected image file does not exist!")
            return
        
        # Get API URL and prompts
        api_url = self.url_entry.get().strip()
        
        # Fix double slash issue
        if api_url.endswith('/'):
            api_url = api_url.rstrip('/')
        
        image_format = self.format_var.get()
        system_prompt = self.system_prompt_text.get("1.0", tk.END).strip()
        user_prompt = self.prompt_text.get("1.0", tk.END).strip()
        temperature = self.temperature_var.get()
        
        if not api_url:
            messagebox.showwarning("No API URL", "Please enter an API URL!")
            return
        
        if not user_prompt:
            user_prompt = "Describe this image."
        
        # Disable send button and start progress
        self.send_button.config(state=tk.DISABLED)
        self.progress_bar.start(10)
        
        # Run in separate thread to avoid blocking UI
        thread = threading.Thread(
            target=self._send_image_thread,
            args=(api_url, image_format, system_prompt, user_prompt, temperature)
        )
        thread.daemon = True
        thread.start()
    
    def _send_image_thread(self, api_url: str, image_format: str, system_prompt: str, user_prompt: str, temperature: float):
        """Thread function to send image to API"""
        try:
            self.log_message(f"\n{'='*60}\n")
            self.log_message(f"Processing image: {self.selected_image_path.name}\n")
            self.log_message(f"Image format: {image_format}\n")
            self.log_message(f"Encoding image to base64...\n")
            
            # Encode image
            base64_image = self.encode_image_to_base64(self.selected_image_path)
            mime_type = self.get_image_mime_type(self.selected_image_path)
            
            # Build messages array
            messages = []
            
            # Add system prompt if provided
            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })
            
            # Build user content based on format
            if image_format == "simple":
                # Simple vLLM format: {"type": "image"}
                user_content = [
                    {"type": "image", "image": f"data:{mime_type};base64,{base64_image}"},
                    {"type": "text", "text": user_prompt}
                ]
            else:
                # OpenAI format: {"type": "image_url", "image_url": {"url": "..."}}
                data_url = f"data:{mime_type};base64,{base64_image}"
                user_content = [
                    {"type": "text", "text": user_prompt},
                    {"type": "image_url", "image_url": {"url": data_url}}
                ]
            
            # Add user message with text and image
            messages.append({
                "role": "user",
                "content": user_content
            })
            
            payload = {
                "messages": messages,
                "temperature": temperature
            }
            
            self.log_message(f"Sending request to {api_url}...\n")
            
            # Send request
            response = requests.post(
                api_url,
                headers={"Content-Type": "application/json"},
                json=payload,
                timeout=120
            )
            
            # Handle response
            if response.status_code == 200:
                self.log_message(f"✓ Success! Status: {response.status_code}\n\n")
                
                # Save configuration after successful request
                self.root.after(0, self.save_config)
                
                try:
                    response_json = response.json()
                    self.log_message("Response:\n")
                    self.log_message(json.dumps(response_json, indent=2))
                    self.log_message("\n")
                    
                    # Extract and display the actual message if available
                    if "choices" in response_json and len(response_json["choices"]) > 0:
                        choice = response_json["choices"][0]
                        if "message" in choice and "content" in choice["message"]:
                            self.log_message("\n" + "="*60 + "\n")
                            self.log_message("Generated Content:\n")
                            self.log_message("="*60 + "\n")
                            self.log_message(choice["message"]["content"])
                            self.log_message("\n" + "="*60 + "\n")
                except json.JSONDecodeError:
                    self.log_message(f"Response (text):\n{response.text}\n")
            else:
                self.log_message(f"✗ Error! Status: {response.status_code}\n")
                self.log_message(f"Response: {response.text}\n")
                
        except requests.RequestException as e:
            self.log_message(f"✗ Request failed: {str(e)}\n")
        except Exception as e:
            self.log_message(f"✗ Error: {str(e)}\n")
        finally:
            # Re-enable button and stop progress
            self.root.after(0, self._finish_processing)
    
    def _finish_processing(self):
        """Finish processing and update UI"""
        self.send_button.config(state=tk.NORMAL)
        self.progress_bar.stop()
    
    def log_message(self, message: str):
        """Log message to output text widget"""
        self.output_text.insert(tk.END, message)
        self.output_text.see(tk.END)
        self.output_text.update_idletasks()
    
    def clear_output(self):
        """Clear the output text"""
        self.output_text.delete(1.0, tk.END)


def main():
    root = tk.Tk()
    app = VLMImageSenderUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
