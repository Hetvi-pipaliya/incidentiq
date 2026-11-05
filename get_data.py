import os, json, urllib.request

os.makedirs("data", exist_ok=True)
base = "https://raw.githubusercontent.com/numenta/NAB/master/"
urllib.request.urlretrieve(
    base + "data/realAWSCloudwatch/ec2_cpu_utilization_24ae8d.csv",
    "data/cpu.csv")
urllib.request.urlretrieve(
    base + "labels/combined_windows.json", "data/labels.json")

labels = json.load(open("data/labels.json"))
w = labels["realAWSCloudwatch/ec2_cpu_utilization_24ae8d.csv"]
json.dump(w, open("data/windows.json", "w"))
print("anomaly windows:", w)