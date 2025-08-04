'''
Code descriptions:
As a high school swimmer, I love competing and being part of the team, but it can sometimes be difficult out of season to know what workouts to do in the pool. This swim workout generator is intended to provide personalized swim sets based on the user's level, stroke, session length, and desired focus, helping swimmers get their best workout in. The code utilizes openAI's API. It first prompts the user for their information. Then, it uses the information to ask ChatGPT's GPT-4 model for a swim set, and returns it to the user. 
'''

#PDF：2028-motivational-standards-age-group.pdf
#Swim Web Link: https://swimswam.com/swim-workouts/


import fitz 
import openai
import requests
from bs4 import BeautifulSoup
import re

def extract_text_from_pdf(pdf_path):

    text = ""
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text += page.get_text("text")
    return text

def parse_swim_standards(pdf_text):

    standards = {}
    lines = pdf_text.split("\n")
    for line in lines:
        match = re.match(r'(\d{2,4})\s*(\w+)\s*SCY\s*([\d:.]+)', line)
        if match:
            event = f"{match.group(1)} {match.group(2)}"
            time = match.group(3)
            standards[event] = time
    return standards

def scrape_workouts(url):

    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    workouts = []
    for workout in soup.find_all('div', class_='workout'):
        workouts.append(workout.get_text(strip=True))
    return workouts

def determine_swimmer_level(time, event, standards):
    
    if event in standards:
        standard_time = float(standards[event].replace(':', '.'))
        input_time = float(time.replace(':', '.'))
        if input_time <= standard_time * 0.90:
            return "AAAA"
        elif input_time <= standard_time * 0.95:
            return "AAA"
        elif input_time <= standard_time * 1.00:
            return "AA"
        elif input_time <= standard_time * 1.05:
            return "A"
        elif input_time <= standard_time * 1.10:
            return "BB"
        else:
            return "B"
    return "Unknown"

def generate_swim_set(events, times, age, gender, duration, focus, taper, equipment, standards, workouts):
   
    levels = {event: determine_swimmer_level(time, event, standards) for event, time in zip(events, times)}
    selected_stroke = input(f"Select which stroke to practice from {events}: ")
    level = levels.get(selected_stroke, "Unknown")
    base_workouts = [w for w in workouts if level in w]
    taper_text = "Race-focused intensity with lower volume." if taper else "Regular volume and intensity."
    prompt = f"""
    Generate a {duration}-minute swim set with recommended time intervals for a {age}-year-old {gender} swimmer.
    Event: {selected_stroke}
    Time: {times[events.index(selected_stroke)]}
    Focus: {focus}
    Taper: {taper_text}
    Available Equipment: {equipment}
    Swimmer Classification: {level}
    Example workouts: {base_workouts[:3]}
    """
    client = openai.OpenAI(api_key="")
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "system", "content": "You are a swim coach."},
                  {"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# Load data from PDF and website

pdf_text = extract_text_from_pdf("filepath/2028-motivational-standards-age-group.pdf")
standards = parse_swim_standards(pdf_text)


workouts = scrape_workouts("https://swimswam.com/swim-workouts/")

# Get user input
events = input("Enter your swim events (comma-separated, e.g., '100m Freestyle, 200m Backstroke'): ").split(", ")
times = input("Enter your best times for each event (comma-separated, e.g., '52.34, 1:55.67'): ").split(", ")
age = int(input("Enter your age: "))
gender = input("Enter your gender (e.g., 'Male', 'Female'): ")
duration = int(input("Enter the desired session duration (in minutes): "))
focus = input("Enter the focus areas (e.g., 'Endurance and sprint finish'): ")
taper = input("Are you in taper? (yes/no): ").strip().lower() == 'yes'
equipment = input("Enter the swimming equipment you have available (e.g., 'Fins, paddles, kickboard'): ")

# Generate and print the swim set
swim_set = generate_swim_set(events, times, age, gender, duration, focus, taper, equipment, standards, workouts)
print(swim_set)
