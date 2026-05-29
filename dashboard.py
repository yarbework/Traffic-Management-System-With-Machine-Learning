import cv2
import serial
import time
import customtkinter as ctk
from ultralytics import YOLO
from threading import Thread

PORT = 'COM5'  
BAUD = 9600

current_mode = "Normal"  
current_phase = 1        
countdown_value = 27     


lane1_green_target = 27
lane2_green_target = 27
YELLOW_DURATION = 3


lane1_cars = 0
lane2_cars = 0


try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(3) 
    print(f"Connected to Arduino on {PORT}")
except Exception as e:
    ser = None
    print("Warning: Arduino not found. Running in simulation mode.")


model = YOLO('yolov8n.pt')


def master_timing_engine():
    global countdown_value, current_phase, lane1_green_target, lane2_green_target
    
    while True:
        time.sleep(1)  
        
        
        if countdown_value > 1:
            countdown_value -= 1
        else:
            
            if current_phase == 1:
                current_phase = 2
                countdown_value = YELLOW_DURATION
            elif current_phase == 2:
                current_phase = 3
                if current_mode == "Normal":
                    countdown_value = 27
                else:
                    countdown_value = lane2_green_target
            elif current_phase == 3:
                current_phase = 4
                countdown_value = YELLOW_DURATION
            elif current_phase == 4:
                current_phase = 1
                if current_mode == "Normal":
                    countdown_value = 27
                else:
                    countdown_value = lane1_green_target

        
        if ser and ser.is_open:
            try:
                ser.write(str(current_phase).encode())
                ser.flush()  
                print(f"Serial TX -> Phase: {current_phase} | Time: {countdown_value}s")
            except Exception as e:
                print(f"Serial Error during transmission: {e}")

def ai_vision_loop():
    global lane1_cars, lane2_cars, lane1_green_target, lane2_green_target
    
    cap = cv2.VideoCapture(0)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        
        results = model(frame, verbose=False)
        temp_l1 = 0
        temp_l2 = 0
        
        for r in results:
            for box in r.boxes:
                x_center = (box.xyxy[0][0] + box.xyxy[0][2]) / 2
                if x_center < 320:
                    temp_l1 += 1
                else:
                    temp_l2 += 1
                        
        lane1_cars = temp_l1
        lane2_cars = temp_l2
        
        if current_mode == "Auto (AI)":
            if lane1_cars > lane2_cars + 2:
                lane1_green_target = 45  
                lane2_green_target = 15  
            elif lane2_cars > lane1_cars + 2:
                lane1_green_target = 15
                lane2_green_target = 45
            else:
                lane1_green_target = 27
                lane2_green_target = 27
                
        cv2.imshow('AI Traffic Monitor', results[0].plot())
        if cv2.waitKey(1) == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("Adaptive Traffic Control Station")
root.geometry("700x550")

def change_mode(selected_mode):
    global current_mode, countdown_value, current_phase
    current_mode = selected_mode
    
    if current_mode == "Normal":
        color = "#3498db"
        l1_slider.configure(state="disabled")
        l2_slider.configure(state="disabled")
        if current_phase in [1, 3]: countdown_value = 27
    elif current_mode == "Manual":
        color = "#e67e22"
        l1_slider.configure(state="normal")
        l2_slider.configure(state="normal")
        if current_phase == 1: countdown_value = lane1_green_target
        if current_phase == 3: countdown_value = lane2_green_target
    else:
        color = "#2ecc71"
        l1_slider.configure(state="disabled")
        l2_slider.configure(state="disabled")
        if current_phase == 1: countdown_value = lane1_green_target
        if current_phase == 3: countdown_value = lane2_green_target
        
    status_label.configure(text=f"SYSTEM STATUS: {current_mode.upper()} CONTROL ACTIVE", text_color=color)

def update_l1_slider(val):
    global lane1_green_target
    if current_mode == "Manual":
        lane1_green_target = int(val)
        l1_val_lbl.configure(text=f"{lane1_green_target}s")

def update_l2_slider(val):
    global lane2_green_target
    if current_mode == "Manual":
        lane2_green_target = int(val)
        l2_val_lbl.configure(text=f"{lane2_green_target}s")

def refresh_gui_loop():
    phase_descriptions = {
        1: "PHASE 1: LANE 1 [GREEN] | LANE 2 [RED]",
        2: "PHASE 2: LANE 1 [YELLOW] | LANE 2 [RED]",
        3: "PHASE 3: LANE 1 [RED] | LANE 2 [GREEN]",
        4: "PHASE 4: LANE 1 [RED] | LANE 2 [YELLOW]"
    }
    
    phase_text = phase_descriptions.get(current_phase, "UNKNOWN STATE")
    lane_status_label.configure(text=phase_text)
    counter_label.configure(text=f"{countdown_value}s")
    
    telemetry = f"Camera Feed Data — Lane 1: {lane1_cars} vehicles | Lane 2: {lane2_cars} vehicles\n"
    telemetry += f"Target Baselines — Lane 1 Green: {lane1_green_target}s | Lane 2 Green: {lane2_green_target}s"
    metrics_label.configure(text=telemetry)
    
    root.after(200, refresh_gui_loop)

ctk.CTkLabel(root, text="Adaptive Traffic Light Control System", font=("Helvetica", 22, "bold")).pack(pady=15)

status_label = ctk.CTkLabel(root, text="SYSTEM STATUS: NORMAL CONTROL ACTIVE", font=("Helvetica", 14, "bold"), text_color="#3498db")
status_label.pack(pady=5)

mode_frame = ctk.CTkFrame(root)
mode_frame.pack(pady=10, fill="x", padx=20)
ctk.CTkButton(mode_frame, text="Normal Mode (Fixed 27s)", command=lambda: change_mode("Normal")).grid(row=0, column=0, padx=10, pady=10)
ctk.CTkButton(mode_frame, text="Manual Mode Sliders", command=lambda: change_mode("Manual")).grid(row=0, column=1, padx=10, pady=10)
ctk.CTkButton(mode_frame, text="AI Density Mode", command=lambda: change_mode("Auto (AI)")).grid(row=0, column=2, padx=10, pady=10)

counter_frame = ctk.CTkFrame(root, fg_color="#2c3e50")
counter_frame.pack(pady=15, fill="x", padx=40)

lane_status_label = ctk.CTkLabel(counter_frame, text="PHASE 1: LANE 1 [GREEN]", font=("Helvetica", 14, "bold"))
lane_status_label.pack(pady=5)

counter_label = ctk.CTkLabel(counter_frame, text="27s", font=("Helvetica", 42, "bold"), text_color="#f1c40f")
counter_label.pack(pady=5)

slider_frame = ctk.CTkFrame(root)
slider_frame.pack(pady=10, fill="x", padx=40)

ctk.CTkLabel(slider_frame, text="Lane 1 Custom Green (s):").grid(row=0, column=0, padx=10, sticky="w")
l1_slider = ctk.CTkSlider(slider_frame, from_=5, to=60, command=update_l1_slider)
l1_slider.set(27)
l1_slider.configure(state="disabled") 
l1_slider.grid(row=0, column=1, padx=10)
l1_val_lbl = ctk.CTkLabel(slider_frame, text="27s")
l1_val_lbl.grid(row=0, column=2, padx=10)

ctk.CTkLabel(slider_frame, text="Lane 2 Custom Green (s):").grid(row=1, column=0, padx=10, sticky="w")
l2_slider = ctk.CTkSlider(slider_frame, from_=5, to=60, command=update_l2_slider)
l2_slider.set(27)
l2_slider.configure(state="disabled") 
l2_slider.grid(row=1, column=1, padx=10)
l2_val_lbl = ctk.CTkLabel(slider_frame, text="27s")
l2_val_lbl.grid(row=1, column=2, padx=10)

metrics_label = ctk.CTkLabel(root, text="Waiting for camera data streams...", font=("Courier New", 12))
metrics_label.pack(pady=15)

Thread(target=master_timing_engine, daemon=True).start()
Thread(target=ai_vision_loop, daemon=True).start()

root.after(100, refresh_gui_loop)
root.mainloop()














# YMK/2026