import random
import time
import tkinter as tk
import threading
import math
import os
from prometheus_client import CollectorRegistry, Gauge
from prometheus_client.exposition import push_to_gateway
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
from matplotlib.figure import Figure

# Set up Grafana credentials and endpoint (use environment variables for security)
gateway_url = os.getenv("GRAFANA_GATEWAY_URL", "https://prometheus-prod-72-prod-eu-west-4.grafana.net/api/prom/push")
username = os.getenv("GRAFANA_USERNAME", "")
password = os.getenv("GRAFANA_API_TOKEN", "")

registry = CollectorRegistry()
temp_gauge = Gauge(
    "production_reflow_temp_celsius",
    "Reflow temp in Celsius",
    registry=registry,
)
yield_gauge = Gauge(
    "production_yield_percent",
    "First pass yield percentage",
    registry=registry,
)


def simulate_production_line(log_widget=None, temp_data=None, yield_data=None, 
                           gauge_canvas=None, temp_gauge_text=None, update_callback=None, 
                           batch_numbers=None, running_flag=None, counter_callback=None):
  if log_widget:
    log_widget.insert(tk.END, "Starting MiniSense-2 Production Line Simulation...\n")
    log_widget.see(tk.END)
    log_widget.update()
  else:
    print("Starting MiniSense-2 Production Line Simulation...")

  batch = 1
  total_produced = 0
  total_good = 0
  total_defective = 0

  while running_flag[0]:  # Keep running until flag is set to False
    reflow_temp = random.uniform(230.0, 265.0)
    boards_processed = random.randint(45, 55)
    boards_failed = random.randint(0, 5)

    boards_passed = boards_processed - boards_failed
    first_pass_yield_pct = (boards_passed / boards_processed) * 100

    status = "NOMINAL" if first_pass_yield_pct >= 90 else "YIELD ALERT"

    # Update totals
    total_produced += boards_processed
    total_good += boards_passed
    total_defective += boards_failed

    log_message = (
        f"Batch {batch:03d}: Yield={first_pass_yield_pct:.1f}% | "
        f"Temp={reflow_temp:.1f}°C | Status={status} | Processed: {boards_processed}\n"
    )

    if log_widget:
      log_widget.insert(tk.END, log_message)
      log_widget.see(tk.END)
      log_widget.update()
    else:
      print(log_message.strip())

    if batch_numbers is not None:
      batch_numbers.append(batch)
    if temp_data is not None:
      temp_data.append(reflow_temp)
    if yield_data is not None:
      yield_data.append(first_pass_yield_pct)

    # Update gauge with animation
    if gauge_canvas is not None and temp_gauge_text is not None:
      gauge_canvas.delete("all")
      draw_gauge(gauge_canvas, 75, 60, reflow_temp, 300, "REFLOW TEMP", "°C")
      temp_gauge_text.config(text=f"Current: {reflow_temp:.1f}°C | Target: 250°C")

    # Update counters via callback
    if counter_callback:
      counter_callback(total_produced, total_good, total_defective)

    if update_callback:
      update_callback()

    temp_gauge.set(reflow_temp)
    yield_gauge.set(first_pass_yield_pct)

    batch += 1
    time.sleep(1)


def draw_gauge(canvas, x, y, value, max_val=300, label="TEMP", unit="°C"):
  radius = 55

  # Draw outer circle
  canvas.create_oval(x-radius, y-radius, x+radius, y+radius, fill="#2a3f5f", 
                    outline="#00CED1", width=3)

  # Draw scale markings
  for i in range(0, 7):
    angle = (i / 6) * math.pi

    # Major tick marks
    tick_start_x = x + (radius - 10) * math.cos(angle)
    tick_start_y = y + (radius - 10) * math.sin(angle)
    tick_end_x = x + (radius - 2) * math.cos(angle)
    tick_end_y = y + (radius - 2) * math.sin(angle)
    canvas.create_line(tick_start_x, tick_start_y, tick_end_x, tick_end_y, 
                      fill="#00CED1", width=2)

    # Scale numbers (0, 50, 100, 150, 200, 250, 300)
    text_x = x + (radius - 22) * math.cos(angle)
    text_y = y + (radius - 22) * math.sin(angle)
    canvas.create_text(text_x, text_y, text=f"{int(i * max_val / 6)}", 
                      font=("Arial", 10, "bold"), fill="#E0E0E0")

  # Draw needle
  needle_angle = (value / max_val) * math.pi
  needle_length = radius - 12
  needle_x = x + needle_length * math.cos(needle_angle)
  needle_y = y + needle_length * math.sin(needle_angle)

  # Determine needle color based on temperature
  if value <= 220:
    needle_color = "#00FF41"  # Green - Safe
  elif value <= 260:
    needle_color = "#FFD700"  # Yellow - Warning
  else:
    needle_color = "#FF1744"  # Red - Danger

  canvas.create_line(x, y, needle_x, needle_y, fill=needle_color, width=5)

  # Draw center hub
  canvas.create_oval(x-7, y-7, x+7, y+7, fill="#FF6B9D", outline="#00CED1", width=2)

  # Draw value display
  canvas.create_text(x, y+40, text=f"{value:.1f}°C", 
                    font=("Arial", 12, "bold"), fill="#FF6B9D")

def animate_button(button, original_color):
  def reset_color():
    button.config(bg=original_color)
  button.config(bg="#00FFFF")
  button.after(100, reset_color)

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Circuitboard Manufacturing System")
    root.geometry("1200x900")

    # Define modern colors
    bg_color = "#0f1419"
    frame_bg = "#1a2332"
    accent_color = "#00CED1"
    dark_accent = "#0a3d42"
    text_color = "#E0E0E0"
    highlight_color = "#FF6B9D"

    root.configure(bg=bg_color)

    # Title section with gradient effect
    title_frame = tk.Frame(root, bg=frame_bg, height=80)
    title_frame.pack(fill=tk.X, padx=0, pady=0)

    # Top accent bar
    accent_bar = tk.Frame(root, bg=accent_color, height=3)
    accent_bar.pack(fill=tk.X, side=tk.TOP, before=title_frame)

    title_label = tk.Label(title_frame, text="█ CIRCUITBOARD MANUFACTURING SYSTEM", 
                        font=("Arial", 18, "bold"), bg=frame_bg, fg=accent_color)
    title_label.pack(pady=5, anchor=tk.W, padx=20)

    subtitle_label = tk.Label(title_frame, text="Industrial Production Line Simulation • Real-time Monitoring Dashboard",
                           font=("Arial", 10), bg=frame_bg, fg=text_color)
    subtitle_label.pack(anchor=tk.W, padx=20)

    # Main content frame
    content_frame = tk.Frame(root, bg=bg_color)
    content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    # Left side frame
    left_frame = tk.Frame(content_frame, bg=bg_color)
    left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

    # Machine state section
    state_section = tk.LabelFrame(left_frame, text="⚙ MACHINE STATE", bg=frame_bg, fg=accent_color, 
                               font=("Arial", 11, "bold"), relief=tk.RIDGE, borderwidth=2)
    state_section.pack(fill=tk.X, pady=(0, 10))

    state_inner = tk.Frame(state_section, bg=dark_accent)
    state_inner.pack(fill=tk.X, padx=5, pady=5)

    state_label = tk.Label(state_inner, text="● RUNNING", font=("Arial", 16, "bold"), 
                        bg=dark_accent, fg="#00FF41")
    state_label.pack(pady=15)

    error_label = tk.Label(state_inner, text="✓ System operational", font=("Arial", 10), 
                        bg=dark_accent, fg=accent_color)
    error_label.pack(pady=(0, 15))

    # Production counters section
    counters_section = tk.LabelFrame(left_frame, text="📊 PRODUCTION COUNTERS", bg=frame_bg, 
                                    fg=accent_color, font=("Arial", 11, "bold"), 
                                    relief=tk.RIDGE, borderwidth=2)
    counters_section.pack(fill=tk.X, pady=(0, 10))

    counters_inner = tk.Frame(counters_section, bg=frame_bg)
    counters_inner.pack(fill=tk.X, padx=5, pady=10)

    # Counter boxes with modern styling
    counter_frame1 = tk.Frame(counters_inner, bg=dark_accent, relief=tk.RIDGE, bd=2)
    counter_frame1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
    tk.Label(counter_frame1, text="Total produced", bg=dark_accent, fg=accent_color, 
            font=("Arial", 9, "bold")).pack(pady=(5, 0))
    total_label = tk.Label(counter_frame1, text="15", bg=dark_accent, fg=highlight_color, 
                          font=("Arial", 24, "bold"))
    total_label.pack(pady=10)

    counter_frame2 = tk.Frame(counters_inner, bg=dark_accent, relief=tk.RIDGE, bd=2)
    counter_frame2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
    tk.Label(counter_frame2, text="Good products", bg=dark_accent, fg=accent_color, 
            font=("Arial", 9, "bold")).pack(pady=(5, 0))
    good_label = tk.Label(counter_frame2, text="14", bg=dark_accent, fg="#00FF41", 
                         font=("Arial", 24, "bold"))
    good_label.pack(pady=10)

    counter_frame3 = tk.Frame(counters_inner, bg=dark_accent, relief=tk.RIDGE, bd=2)
    counter_frame3.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
    tk.Label(counter_frame3, text="Defective", bg=dark_accent, fg=accent_color, 
            font=("Arial", 9, "bold")).pack(pady=(5, 0))
    defective_label = tk.Label(counter_frame3, text="1", bg=dark_accent, fg="#FF1744", 
                              font=("Arial", 24, "bold"))
    defective_label.pack(pady=10)

    # Production stations section
    stations_section = tk.LabelFrame(left_frame, text="🏭 PRODUCTION STATIONS", bg=frame_bg, 
                                    fg=accent_color, font=("Arial", 11, "bold"),
                                    relief=tk.RIDGE, borderwidth=2)
    stations_section.pack(fill=tk.X, pady=(0, 10))

    stations_label = tk.Label(stations_section, text="Currently processing: 3, Component Assembly", 
                             bg=frame_bg, fg=text_color, font=("Arial", 9))
    stations_label.pack(padx=10, pady=10, anchor=tk.W)

    # Progress bar with modern styling
    progress_bg = tk.Canvas(stations_section, bg=frame_bg, height=25, highlightthickness=0)
    progress_bg.pack(fill=tk.X, padx=10, pady=(0, 10))
    progress_bg.create_rectangle(0, 0, 400, 25, fill="#2a3f5f", outline=accent_color, width=2)
    progress_bg.create_rectangle(2, 2, 200, 23, fill=accent_color, outline="")

    # Quality control section
    quality_section = tk.LabelFrame(left_frame, text="⚠ QUALITY CONTROL / FAULTS", bg=frame_bg, 
                                   fg=accent_color, font=("Arial", 11, "bold"),
                                   relief=tk.RIDGE, borderwidth=2)
    quality_section.pack(fill=tk.X, pady=(0, 10))

    fault_label = tk.Label(quality_section, text="🔴 P-5009: Reflow temperature exceeded", 
                          bg=frame_bg, fg="#FF1744", font=("Arial", 10, "bold"))
    fault_label.pack(padx=10, pady=10, anchor=tk.W)

    # Production event log section
    log_section = tk.LabelFrame(left_frame, text="📋 PRODUCTION EVENT LOG", bg=frame_bg, 
                               fg=accent_color, font=("Arial", 11, "bold"),
                               relief=tk.RIDGE, borderwidth=2)
    log_section.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

    # Scrollbar for log
    scrollbar = tk.Scrollbar(log_section)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)

    log_text = tk.Text(log_section, height=8, bg="#1a1f2e", fg=accent_color, 
                       yscrollcommand=scrollbar.set, font=("Courier", 9),
                       relief=tk.SUNKEN, bd=1, insertbackground=accent_color)
    log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    scrollbar.config(command=log_text.yview)

    log_text.insert(tk.END, "System initialized...\n")
    log_text.insert(tk.END, "Production line ready\n")

    # Right side frame - Operator controls
    right_frame = tk.Frame(content_frame, bg=bg_color)
    right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))

    control_section = tk.LabelFrame(right_frame, text="🎮 OPERATOR CONTROLS", bg=frame_bg, 
                                   fg=accent_color, font=("Arial", 11, "bold"),
                                   relief=tk.RIDGE, borderwidth=2)
    control_section.pack(fill=tk.BOTH, expand=True, padx=(5, 0))

    button_frame = tk.Frame(control_section, bg=frame_bg)
    button_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=20)

    # Data tracking for graphs
    temp_data = []
    yield_data = []
    batch_numbers = []
    running_flag = [False]  # Use list so it can be modified in nested function
    simulation_thread = [None]  # Store thread reference

    def on_start():
      if not running_flag[0]:  # Only start if not already running
        animate_button(start_btn, "#00CED1")
        state_label.config(text="● RUNNING", fg="#00FF41")
        error_label.config(text="✓ System operational", fg=accent_color)
        running_flag[0] = True

        def update_counters(total, good, defective):
          total_label.config(text=str(total))
          good_label.config(text=str(good))
          defective_label.config(text=str(defective))

        def update_graphs():
          ax1.clear()
          if batch_numbers and temp_data:
            ax1.plot(batch_numbers, temp_data, color="#00CED1", linewidth=2, marker='o', markersize=4)
          ax1.set_title("Reflow Temperature", color=accent_color, fontsize=10, fontweight='bold')
          ax1.set_ylabel("Temperature (°C)", color=accent_color)
          ax1.set_facecolor("#1a2332")
          ax1.tick_params(colors=accent_color)
          ax1.grid(True, alpha=0.2, color=accent_color)

          ax2.clear()
          if batch_numbers and yield_data:
            ax2.plot(batch_numbers, yield_data, color="#00FF41", linewidth=2, marker='s', markersize=4)
          ax2.set_title("First Pass Yield", color=accent_color, fontsize=10, fontweight='bold')
          ax2.set_ylabel("Yield %", color=accent_color)
          ax2.set_xlabel("Batch #", color=accent_color)
          ax2.set_facecolor("#1a2332")
          ax2.tick_params(colors=accent_color)
          ax2.grid(True, alpha=0.2, color=accent_color)

          fig.patch.set_facecolor("#1a2332")
          canvas_graph.draw()

        simulation_thread[0] = threading.Thread(target=simulate_production_line, 
                                 args=(log_text, temp_data, yield_data, gauge_canvas, 
                                      temp_gauge_text, update_graphs, batch_numbers, running_flag, update_counters))
        simulation_thread[0].daemon = True
        simulation_thread[0].start()

    def on_stop():
      animate_button(stop_btn, "#FF6B9D")
      running_flag[0] = False
      state_label.config(text="⏹ STOPPED", fg="#FF1744")
      error_label.config(text="⚠ System halted", fg="#FF6B9D")

    def on_reset():
      animate_button(reset_btn, "#FFB627")
      running_flag[0] = False
      state_label.config(text="⚡ IDLE", fg=accent_color)
      error_label.config(text="Ready to start", fg=accent_color)
      total_label.config(text="0")
      good_label.config(text="0")
      defective_label.config(text="0")

      temp_data.clear()
      yield_data.clear()
      batch_numbers.clear()

      log_text.delete(1.0, tk.END)
      log_text.insert(tk.END, "System reset\n")

      gauge_canvas.delete("all")
      ax1.clear()
      ax2.clear()
      canvas_graph.draw()

    start_btn = tk.Button(button_frame, text="▶ START", font=("Arial", 12, "bold"), 
                         bg="#00CED1", fg="#0f1419", command=on_start, padx=20, pady=15,
                         relief=tk.RAISED, bd=2, activebackground="#00FFFF", activeforeground="#000000")
    start_btn.pack(fill=tk.X, pady=8)

    stop_btn = tk.Button(button_frame, text="⏹ STOP", font=("Arial", 12, "bold"), 
                        bg="#FF6B9D", fg="#fff", command=on_stop, padx=20, pady=15,
                        relief=tk.RAISED, bd=2, activebackground="#FF1744", activeforeground="#fff")
    stop_btn.pack(fill=tk.X, pady=8)

    reset_btn = tk.Button(button_frame, text="↻ RESET", font=("Arial", 12, "bold"), 
                         bg="#FFB627", fg="#000", command=on_reset, padx=20, pady=15,
                         relief=tk.RAISED, bd=2, activebackground="#FFC947", activeforeground="#000")
    reset_btn.pack(fill=tk.X, pady=8)

    # Add temperature gauge section
    gauge_section = tk.LabelFrame(right_frame, text="🌡 TEMPERATURE GAUGE", bg=frame_bg,
                                 fg=accent_color, font=("Arial", 11, "bold"),
                                 relief=tk.RIDGE, borderwidth=2)
    gauge_section.pack(fill=tk.BOTH, expand=True, padx=(5, 0), pady=(10, 0))

    gauge_canvas = tk.Canvas(gauge_section, bg=frame_bg, height=150, highlightthickness=0)
    gauge_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    temp_gauge_text = tk.Label(gauge_section, text="Current: 245.0°C", bg=frame_bg, 
                              fg=highlight_color, font=("Arial", 10, "bold"))
    temp_gauge_text.pack(pady=(0, 10))

    # Add graphs section
    graph_section = tk.LabelFrame(right_frame, text="📈 REAL-TIME GRAPHS", bg=frame_bg,
                                 fg=accent_color, font=("Arial", 11, "bold"),
                                 relief=tk.RIDGE, borderwidth=2)
    graph_section.pack(fill=tk.BOTH, expand=True, padx=(5, 0), pady=(10, 0))

    fig = Figure(figsize=(5, 4), dpi=80, facecolor="#1a2332")
    ax1 = fig.add_subplot(211)
    ax2 = fig.add_subplot(212)

    ax1.set_facecolor("#1a2332")
    ax2.set_facecolor("#1a2332")

    canvas_graph = FigureCanvasTkAgg(fig, master=graph_section)
    canvas_graph.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    root.mainloop()
