from scipy.ndimage import median_filter
from scipy.signal import savgol_filter
from scipy.signal import butter, filtfilt
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


#Simple Moving Average
def simple_moving_average(data, window=50):
    half = window // 2
    smoothed = []

    for i in range(len(data)):
        #get the winodw boundaries, ensuring it doesn't go out of bounds. 
        start = max(0, i - half)
        end = min(len(data), i + half + 1)

        #get the window values, compute the mean, append to smoothed list
        window_vals = data[start:end]
        smoothed.append(np.mean(window_vals))
    
    return np.array(smoothed)


#Weighted Moving Average
def weighted_moving_average(data, weights=[1, 2, 3, 2, 1]):

    w = np.array(weights, float)
    w = w / w.sum()       
    half = len(w) // 2
    smoothed = []

    for i in range(len(data)):
        start = max(0, i - half)
        end = min(len(data), i + half + 1)

        # Select matching weights for truncated windows at edges
        w_start = half - (i - start)
        w_end = w_start + (end - start)

        window_vals = data[start:end]
        window_weights = w[w_start:w_end]

        smoothed.append(np.sum(window_vals * window_weights))

    return np.array(smoothed)

#Exponential Moving Average
def exponential_moving_average(data, alpha=0.2):
    ema = np.zeros_like(data, dtype=float)
    ema[0] = data[0]  # initialize first value

    for i in range(1, len(data)):
        ema[i] = alpha * data[i] + (1 - alpha) * ema[i - 1]

    return ema


#Median filter
def median_filter_custom(data, window=5):
    half = window // 2
    filtered = []

    for i in range(len(data)):
        start = max(0, i - half)
        end = min(len(data), i + half + 1)

        window_vals = data[start:end]
        filtered.append(np.median(window_vals))

    return np.array(filtered)

#Savitzky-Golay filter
def savitzky_golay_filter(data, window=5, order=2):
    return savgol_filter(data, window_length=window, polyorder=order)

#Butterworth filter
def butterworth_filter(data, cutoff, fs, order=4):
    nyquist = 0.5 * fs
    normal_cutoff = cutoff / nyquist

    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    filtered = filtfilt(b, a, data)

    return filtered
def process_emg(input_file, fs=1000, cutoff=20):
    df = pd.read_csv(input_file)
    raw = df["analog_reading"].values.astype(float)

    butter_sig = butterworth_filter(raw, cutoff=cutoff, fs=fs, order=4)
    sma = simple_moving_average(raw)
    wma = weighted_moving_average(raw)
    ema = exponential_moving_average(raw)
    med = median_filter_custom(raw)
    sg = savitzky_golay_filter(raw)


def rms(x):
    return np.sqrt(np.mean(x**2))

def snr_db(signal, noise):
    return 10 * np.log10(np.mean(signal**2) / np.mean(noise**2))

    snr_raw = {
        "Butterworth": snr_db(butter_sig, raw - butter_sig),
        "SMA": snr_db(sma, raw - sma),
        "WMA": snr_db(wma, raw - wma),
        "EMA": snr_db(ema, raw - ema),
        "Median": snr_db(med, raw - med),
        "Savitzky-Golay": snr_db(sg, raw - sg),
    }

    snr_vs_butter = {
        "SMA": snr_db(butter_sig, butter_sig - sma),
        "WMA": snr_db(butter_sig, butter_sig - wma),
        "EMA": snr_db(butter_sig, butter_sig - ema),
        "Median": snr_db(butter_sig, butter_sig - med),
        "Savitzky-Golay": snr_db(butter_sig, butter_sig - sg),
    }

    rms_err = {
        "SMA": rms(butter_sig - sma),
        "WMA": rms(butter_sig - wma),
        "EMA": rms(butter_sig - ema),
        "Median": rms(butter_sig - med),
        "Savitzky-Golay": rms(butter_sig - sg),
    }

    out = pd.DataFrame({
        "raw": raw,
        "butterworth": butter_sig,
        "sma": sma,
        "wma": wma,
        "ema": ema,
        "median": med,
        "savitzky_golay": sg
    })
    out.to_csv("filtered_outputs.csv", index=False)

    plt.figure(figsize=(14, 8))
    plt.plot(raw, alpha=0.3, label="Raw")
    plt.plot(butter_sig, label="Butterworth", linewidth=2)
    plt.plot(sma, label="SMA")
    plt.plot(wma, label="WMA")
    plt.plot(ema, label="EMA")
    plt.plot(med, label="Median")
    plt.plot(sg, label="Savitzky-Golay")
    plt.legend()
    plt.title("EMG Filtering Methods Comparison")
    plt.grid(True)
    plt.show()

    print("\n=== SNR vs RAW (higher = better noise removal) ===")
    for k, v in snr_raw.items():
        print(f"{k}: {v:.3f} dB")

    print("\n=== SNR vs Butterworth (higher = closer to gold standard) ===")
    for k, v in snr_vs_butter.items():
        print(f"{k}: {v:.3f} dB")

    print("\n=== RMS Error vs Butterworth (lower = better) ===")
    for k, v in rms_err.items():
        print(f"{k}: {v:.6f}")

    print("\nSaved all outputs to filtered_outputs.csv")

process_emg("busang_cleaned.csv", fs=1000, cutoff=20)