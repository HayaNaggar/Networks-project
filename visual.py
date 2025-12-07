# ================================
# 1) Upload trace files
# ================================
from google.colab import files
uploaded = files.upload()

print("Uploaded files:", list(uploaded.keys()))


# ================================
# 2) Clean any NDN trace file
# ================================
import pandas as pd
import matplotlib.pyplot as plt
import glob

def clean_trace(filename, sep_guess=True):
    """
    Cleans ns-3/ndnSIM trace file:
    - Removes comment lines
    - Converts to DataFrame
    - Handles tab or space separated files
    """
    if sep_guess:
        try:
            df = pd.read_csv(filename, sep="\t", comment="#")
        except:
            df = pd.read_csv(filename, sep="\s+", comment="#")
    else:
        df = pd.read_csv(filename, sep="\t", comment="#")

    df = df.dropna(axis=1, how="all")  # remove empty columns
    return df


# ================================
# 3) Load and clean known trace files
# ================================
delay = None
rate_files = []
cs = None

for f in uploaded.keys():
    name = f.lower()
    if "delay" in name:
        delay = clean_trace(f)
        print("Loaded delay trace:", f)

    elif "rate" in name:
        rate_files.append(f)
        print("Found rate trace:", f)

    elif "cs" in name:
        cs = clean_trace(f)
        print("Loaded cache trace:", f)


# ================================
# 4) PLOTS
# ================================
plt.style.use('seaborn-v0_8')


# ==== Delay vs Time ====
if delay is not None:
    delay["Delay_ms"] = delay["DelayS"] * 1000

    plt.figure(figsize=(10,5))
    plt.plot(delay["Time"], delay["Delay_ms"])
    plt.xlabel("Time (s)")
    plt.ylabel("Delay (ms)")
    plt.title("NDN Delay Over Time")
    plt.grid(True)
    plt.show()


# ==== Hop Count ====
if delay is not None:
    if "HopCount" in delay.columns:
        plt.figure(figsize=(10,5))
        plt.plot(delay["Time"], delay["HopCount"])
        plt.xlabel("Time (s)")
        plt.ylabel("Hop Count")
        plt.title("Hop Count Over Time")
        plt.grid(True)
        plt.show()


# ==== Cache Hits / Misses ====
if cs is not None:
    plt.figure(figsize=(10,5))
    plt.plot(cs["Time"], cs["Hits"], label="Hits")
    plt.plot(cs["Time"], cs["Misses"], label="Misses")
    plt.xlabel("Time (s)")
    plt.ylabel("Count")
    plt.title("Content Store Hits vs Misses")
    plt.legend()
    plt.grid(True)
    plt.show()


# ==== L3 Rate: Throughput per Node ====
if len(rate_files) > 0:
    plt.figure(figsize=(12,6))

    for f in rate_files:
        df = clean_trace(f)
        label = f.replace(".txt","").replace(".csv","")
        plt.plot(df["Time"], df.iloc[:,1], label=label)  # 2nd column = rate

    plt.xlabel("Time (s)")
    plt.ylabel("Packet Rate")
    plt.title("NDN L3 Packet Rate per Node")
    plt.legend()
    plt.grid(True)
    plt.show()


# ================================
# 5) Save cleaned CSV files
# ================================
if delay is not None:
    delay.to_csv("clean_delay.csv", index=False)
if cs is not None:
    cs.to_csv("clean_cs.csv", index=False)
for f in rate_files:
    clean_trace(f).to_csv("clean_" + f.replace(".txt", ".csv"), index=False)

print("Cleaned CSV files saved.")

# Download cleaned CSVs (optional)
# files.download("clean_delay.csv")






















import pandas as pd
import matplotlib.pyplot as plt

# ================================
# 1) Load cleaned CSV files
# ================================
try:
    delay_df = pd.read_csv("clean_delay.csv")
    print("Loaded clean_delay.csv")
except FileNotFoundError:
    delay_df = None
    print("clean_delay.csv not found.")

try:
    cache_df = pd.read_csv("clean_cs.csv")
    print("Loaded clean_cs.csv")
except FileNotFoundError:
    cache_df = None
    print("clean_cs.csv not found.")
    
try:
    face_df = pd.read_csv("clean_face.csv")
    print("Loaded clean_face.csv")
except FileNotFoundError:
    face_df = None
    print("clean_face.csv not found.")


# ================================
# 2) PLOTS 
# ================================
plt.style.use('seaborn-v0_8')
print("\n--- Generating Plots ---")

# --- Delay vs Time ---
if delay_df is not None and "Delay_ms" in delay_df.columns:
    plt.figure(figsize=(10,5))
    plt.plot(delay_df["Time"], delay_df["Delay_ms"], marker='.', linestyle='', markersize=1)
    plt.xlabel("Time (s)")
    plt.ylabel("Delay (ms)")
    plt.title("📦 NDN Data Packet Delay Over Time")
    plt.grid(True)
    plt.savefig("delay_vs_time_replot.png")
    print("Generated: delay_vs_time_replot.png")


# --- Hop Count ---
if delay_df is not None and "HopCount" in delay_df.columns:
    plt.figure(figsize=(10,5))
    plt.plot(delay_df["Time"], delay_df["HopCount"], marker='.', linestyle='', markersize=1)
    plt.xlabel("Time (s)")
    plt.ylabel("Hop Count")
    plt.title("🗺️ Hop Count Over Time")
    plt.grid(True)
    plt.savefig("hop_count_replot.png")
    print("Generated: hop_count_replot.png")


# --- Cache Hits / Misses ---
if cache_df is not None:
    # Re-pivot the data from the clean file to separate Hits/Misses
    cache_pivot = cache_df.pivot_table(index="Time", columns="Type", values="Packets", aggfunc='sum').fillna(0)
    
    hits_col = "CacheHits"
    misses_col = "CacheMisses"

    if hits_col in cache_pivot.columns or misses_col in cache_pivot.columns:
        plt.figure(figsize=(10,5))

        if hits_col in cache_pivot.columns:
            plt.plot(cache_pivot.index, cache_pivot[hits_col], label="Hits")

        if misses_col in cache_pivot.columns:
            plt.plot(cache_pivot.index, cache_pivot[misses_col], label="Misses")

        plt.xlabel("Time (s)")
        plt.ylabel("Cumulative Count")
        plt.title("💾 Content Store Hits vs Misses Over Time")
        plt.legend()
        plt.grid(True)
        plt.savefig("cache_hits_misses_replot.png")
        print("Generated: cache_hits_misses_replot.png")


# --- L3 Rate: Total Throughput (Packets/s) ---
if face_df is not None:
    # Filter and group the data from the clean file for plotting
    outdata_df = face_df[face_df["Type"] == "OutData"].groupby("Time")["Packets"].sum().reset_index()
    outinterests_df = face_df[face_df["Type"] == "OutInterests"].groupby("Time")["Packets"].sum().reset_index()

    if not outdata_df.empty or not outinterests_df.empty:
        plt.figure(figsize=(12,6))

        if not outdata_df.empty:
            plt.plot(outdata_df["Time"], outdata_df["Packets"], label="OutData Packets (Throughput)")

        if not outinterests_df.empty:
            plt.plot(outinterests_df["Time"], outinterests_df["Packets"], label="OutInterests Packets (Demand)")

        plt.xlabel("Time (s)")
        plt.ylabel("Packet Rate")
        plt.title("🚀 NDN L3 Packet Rate (OutData & OutInterests) Over Time")
        plt.legend()
        plt.grid(True)
        plt.savefig("l3_packet_rate_replot.png")
        print("Generated: l3_packet_rate_replot.png")

print("\n✅ Plotting complete.")