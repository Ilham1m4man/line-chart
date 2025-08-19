from bokeh.plotting import figure, show
from bokeh.models import DatetimeTickFormatter
import pandas as pd
from datetime import timedelta, datetime
import re

def parse_iperf_data(filename):
    data = []
    current_timestamp = None
    previous_datetime = None
    
    timestamp_pattern = r"Timestamp: (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})"
    sender_pattern = r".*\s+(\d+\.?\d*)\s+(Mbits/sec|Kbits/sec).*sender"
    
    with open(filename, 'r') as file:
        for line in file:
            # Cari timestamp
            timestamp_match = re.search(timestamp_pattern, line)
            if timestamp_match:
                current_timestamp = timestamp_match.group(1)
                continue
            
            # Cari sender speed
            sender_match = re.search(sender_pattern, line)
            if sender_match and current_timestamp:
                current_datetime = datetime.strptime(current_timestamp, "%Y-%m-%d %H:%M:%S")
                
                if previous_datetime is not None:
                    time_diff_hours = (current_datetime - previous_datetime).total_seconds() / 3600
                    
                    # Kalo datanya gk ada speed jd 0 Mbps
                    if time_diff_hours > 2:
                        zero_time1 = previous_datetime + timedelta(minutes=1)
                        data.append({
                            'timestamp': zero_time1.strftime("%Y-%m-%d %H:%M:%S"),
                            'speed': 0.0
                        })
                        
                        zero_time2 = current_datetime - timedelta(minutes=1)
                        data.append({
                            'timestamp': zero_time2.strftime("%Y-%m-%d %H:%M:%S"),
                            'speed': 0.0
                        })
                
                speed = float(sender_match.group(1))
                unit = sender_match.group(2)
                
                if unit == "Kbits/sec":
                    speed = speed / 1000
                    
                data.append({
                    'timestamp': current_timestamp,
                    'speed': speed
                })
                
                previous_datetime = current_datetime
                
    return data

data = parse_iperf_data('soal_chart_bokeh.txt')

# Convert ke DataFrame
df = pd.DataFrame(data)

df['timestamp'] = pd.to_datetime(df['timestamp'])
df = df.sort_values('timestamp')

# Buat figure
p = figure(
    title= "Testing Jaringan",
    x_axis_label= 'DATE TIME',
    y_axis_label= 'Speed (Mbps)',
    x_axis_type= "datetime",
    width= 1440,
    height= 800,
    tools= "pan, wheel_zoom, box_zoom, reset, save"
)

# Format tampilan datetime di x_axis
p.xaxis.formatter = DatetimeTickFormatter(
    hours=["%d/%m/%Y %H:%M:%S"],
    days=["%d/%m/%Y %H:%M:%S"],
    months=["%d/%m/%Y %H:%M:%S"],
    years=["%d/%m/%Y %H:%M:%S"]
)

# Line
line = p.line(
    df['timestamp'],
    df['speed'],
    line_width=2,
    color='blue',
    alpha=0.8,
)

show(p)