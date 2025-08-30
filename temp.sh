clear 

for f in {1..15}
do
    vcgencmd measure_temp
    sysbench cpu --cpu-max-prime=5000 --threshold=4 --time=120 run >/dev/null 2>&1
done    
    vcgencmd mearure_temp