from vision import save_screen
from chart_ai import analyze_chart

print("Capturing chart...")

filename = save_screen()

print("Analyzing chart...")

result = analyze_chart(filename)

print("\nAI ANALYSIS:\n")

print(result)
