while true; do
  ps -Ao pid,pcpu,pmem,rss,vsz,command  | grep '/' | grep -v awk | grep -E 'java|Python' | \
  awk -v d="$(date '+%Y-%m-%dT%H:%M:%S')" '{
    # Determine type based on the command path
    type = ($6 ~ /java/) ? "Java" : "Python";

    # Print the date, stats, and the proces type
    printf "%s,%s,%s,%s,%s,%s,%s\n", d,$1,$2,$3,$4,$5,type
  }'
  sleep 1
done > get_stats.log