import os
import random
import re
import json
import argparse
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()

# Retrieve configurations from environment variables
api_key = os.getenv("OPENAI_API_KEY")
model_name = "gpt-4o"  # Replacing the model

# Initialize OpenAI client
client = OpenAI(api_key=api_key)


def get_unique_values(input, output):
    """Extract unique values from both input and output grids."""
    input_values = set(int(x) for row in input.strip().split('\n') for x in row.split())
    output_values = set(int(x) for row in output.strip().split('\n') for x in row.split())
    return input_values.union(output_values)

def add_noise_to_input(input_grid: str, output_grid: str, noise_level: float, num_versions_inputs: int) -> list:
    """Generate multiple noisy versions of the input grid."""
    
    matrix = [list(map(int, row.split())) for row in input_grid.strip().split('\n')]
    total_elements = len(matrix) * len(matrix[0])
    num_changes = int(noise_level * total_elements)

    unique_values = get_unique_values(input_grid, output_grid)
    noisy_inputs = []

    for _ in range(num_versions_inputs):
        noisy_matrix = [row[:] for row in matrix]  
        flip_indices = set()

        while len(flip_indices) < num_changes:
            i = random.randint(0, len(noisy_matrix) - 1)
            j = random.randint(0, len(noisy_matrix[0]) - 1)
            flip_indices.add((i, j))

        for i, j in flip_indices:
            original_value = noisy_matrix[i][j]
            possible_values = [x for x in unique_values if x != original_value]
            if possible_values:
                noisy_matrix[i][j] = random.choice(possible_values)

        noisy_inputs.append('\n'.join(' '.join(map(str, row)) for row in noisy_matrix))

    return noisy_inputs 
def add_noise_to_output(input_grid: str, output_grid: str, noise_level: float, num_versions_outputs: int) -> list:
    """Generate multiple noisy versions of the output grid."""
    
    matrix = [list(map(int, row.split())) for row in output_grid.strip().split('\n')]
    total_elements = len(matrix) * len(matrix[0])
    num_changes = int(noise_level * total_elements)

    unique_values = get_unique_values(input_grid, output_grid)
    noisy_outputs = []

    for _ in range(num_versions_outputs):
        noisy_matrix = [row[:] for row in matrix]  
        flip_indices = set()

        while len(flip_indices) < num_changes:
            i = random.randint(0, len(noisy_matrix) - 1)
            j = random.randint(0, len(noisy_matrix[0]) - 1)
            flip_indices.add((i, j))

        for i, j in flip_indices:
            original_value = noisy_matrix[i][j]
            possible_values = [x for x in unique_values if x != original_value]
            if possible_values:
                noisy_matrix[i][j] = random.choice(possible_values)

        noisy_outputs.append('\n'.join(' '.join(map(str, row)) for row in noisy_matrix))

    return noisy_outputs

    
def add_noise_to_prompt(prompt: str, num_changes: float, num_versions_inputs: int, num_versions_outputs: int, mode="input") -> str:
    if num_changes <= 0:
        return prompt
    input_pattern = r"(Example\d+:\nInput:\n)([\s\S]*?)(\n\nOutput:\n)([\s\S]*?)(?=\n\n|Example|\Z)"
    output_pattern = r"(Example\d+:\nInput:\n(?:\d+[\s\d]*\n)+\nOutput:\n)((?:\d+[\s\d]*\n)+)"
    count = 1
    if mode == "input":
        def generate_noisy_inputs(match):
            nonlocal count 
            example_text, input_grid, middle_text, output_grid = match.groups()
            noisy_inputs = add_noise_to_input(input_grid, output_grid, num_changes, num_versions_inputs)
            # Generate separate examples for each noisy input
            noisy_examples = [
                        f"Example {count+i}:\n\nInput:\n{noisy_input}\n\nOutput:\n{output_grid}\n"
                        for i, noisy_input in enumerate(noisy_inputs)
                    ]
            count += len(noisy_inputs)
            return '\n\n'.join(noisy_examples)

        return re.sub(input_pattern, generate_noisy_inputs, prompt)

    elif mode == "output": 
        def generate_noisy_outputs(match):
            nonlocal count  # Ensure the counter is shared

            full_text, output_grid = match.groups()  # Now we get only 2 values

            # Remove all occurrences of 'ExampleX:\nInput:' where X is any number
            full_text = re.sub(r"Example\d+:\nInput:\n", "", full_text)

            # Extract input section from full_text
            input_text, output_text = full_text.split("\nOutput:\n", 1)

            # Generate noisy outputs
            noisy_outputs = add_noise_to_output("", output_grid, num_changes, num_versions_outputs)

            # Format each noisy version correctly
            formatted_noisy_outputs = '\n\n'.join(
                f"Example{count + i}\nInput:\n{input_text}\nOutput:\n{o}\n"
                for i, o in enumerate(noisy_outputs)
            )

            count += len(noisy_outputs)  # Ensure numbering continues across calls
            return formatted_noisy_outputs

        return re.sub(output_pattern, generate_noisy_outputs, prompt)


        # return re.sub(output_pattern, generate_noisy_outputs, prompt)
    

    return prompt

def generate_completion(input_text: str, num_changes: float, num_versions_inputs: int, num_versions_outputs: int, max_tokens=800, temperature=1.0):
    if num_changes > 0:
        input_text = add_noise_to_prompt(input_text, num_changes, num_versions_inputs, num_versions_outputs, mode="output")

    chat_prompt = [{"role": "system", "content": input_text}]

    completion = client.chat.completions.create(
        model=model_name,  # Updated model
        messages=chat_prompt,
        max_tokens=max_tokens,
        temperature=temperature,
        top_p=0.95,
        frequency_penalty=0,
        presence_penalty=0,
        stream=False,
    )

    return completion.choices[0].message.content.strip()

def process_json_and_format(file_path):
    with open(file_path, 'r') as file:
        data = json.load(file)

    examples = []
    # Original Prompt:
    # result = "Find the common rule that maps an input grid to an output grid, given the examples below.\n\n"

    # 1 noisy input prompt 2-shot
    # result="Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the input grids, such that different input grids may map to the same output. In Example 1, noisy input grids 1 map to the same output grid. Similarly, noisy input grids 2 map to their respective output grid.\n\n"
    
    #3-noisy input prompt 2-shot example
    # result = "Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the input grids, meaning that different noisy input grids may map to the same output. In Examples 1 to 3, noisy input grids map to the same output grid. In Examples 4 to 6, noisy input grids map to their respective output grids.\n\n"
    
    #9-noisy input prompt 2-shot example
    result = "Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the input grids, meaning that different noisy input grids may map to the same output. In Examples 1 to 9, each example contains a noisy input grid that maps to the same output grid. In Examples 10 to 18, each example contains a noisy input grid that maps to its respective output grid.\n\n"
    
    # 1 noisy input prompt 3-shot
    # result="Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the input grids, such that different input grids may map to the same output. In Example 1, noisy input grids 1 map to the same output grid. Similarly, noisy input grids 2 and 3 map to their respective output grid.\n\n"
    
    # 3- noisy input prompt 3-shot
    # result = "Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the input grids, meaning that different noisy input grids may map to the same output. In Examples 1 to 3, noisy input grids map to the same output grid. In Examples 4 to 6, noisy input grids map to their respective output grids. In Examples 7 to 9, noisy input grids map to their respective output grids.\n\n"
    
    #9-noisy input prompt 3 shot
    # result = "Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the input grids, meaning that different noisy input grids may map to the same output. In Examples 1 to 9, each example contains a noisy input grid that maps to the same output grid. In Examples 10 to 18, each example contains a noisy input grid that maps to its respective output grid. In Examples 19 to 27, each example contains a noisy input grid that maps to its respective output grid. \n\n"
    
    # 1-noisy output prompt 2-shot:
    # result = "Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the output grids, such that different output grids may map to the same input. In Example 1, noisy output grids 1 map to the same input grid. Similarly, noisy output grids 2 map to their respective input grid.\n\n"
    
    # 3-noisy output prompt for 2-shot examples:
    # result = "Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the output grids, meaning that different noisy output grids may map to the same input. In Examples 1 to 3, each example contains a noisy output grid that maps to the same input grid. In Examples 4 to 6, each example contains a noisy output grid that maps to its respective input grid.\n\n"
    
    #9- noisy output prompt 2-shot
    # result = "Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the output grids, meaning that different noisy output grids may map to the same input. In Examples 1 to 9, each example contains a noisy output grid that maps to the same input grid. In Examples 10 to 18, each example contains a noisy output grid that maps to its respective input grid. \n\n"
    
    # 1-noisy output prompt 3-shot:
    # result = "Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the output grids, such that different output grids may map to the same input. In Example 1, noisy output grids 1 map to the same input grid. Similarly, noisy output grids 2 and 3 map to their respective input grid.\n\n"
    
    #3-noisy output prompt 3- shot
    # result = "Find the common rule that maps an input grid to an output grid, given the examples below. Note that random noise has been added to the output grids, meaning that different noisy output grids may map to the same input. In Examples 1 to 3, each example contains a noisy output grid that maps to the same input grid. In Examples 4 to 6, each example contains a noisy output grid that maps to its respective input grid. In Examples 7 to 9, each example contains a noisy output grid that maps to its respective input grid.\n\n"
    
    #3 -noisy output prompt 3-shot
    # result = "Find the common rule that maps an input grid to an output grid, given the examples below.Note that random noise has been added to the output grids, meaning that different noisy output grids may map to the same input. In Examples 1 to 9, each example contains a noisy output grid that maps to the same input grid. In Examples 10 to 18, each example contains a noisy output grid that maps to its respective input grid. In Examples 19 to 27, each example contains a noisy output grid that maps to its respective input grid.\n\n"
    
    
    for idx, example in enumerate(data['train'], start=1):
        input_grid = example['input']
        output_grid = example.get('output')
        formatted_example = f"Example{idx}:\nInput:\n"
        formatted_example += "\n".join(" ".join(map(str, row)) for row in input_grid)
        formatted_example += "\n\nOutput:\n"
        formatted_example += "\n".join(" ".join(map(str, row)) for row in output_grid)
        formatted_example += "\n"
        examples.append(formatted_example)

    examples.append("\nBelow is a test input grid. \nPredict the corresponding output. \nDon't show any other information in Output. \nShow only trial outputs. Below trial don't show the output word or any other information\n")

    for idx, example in enumerate(data['test'], start=1):
        input_grid = example['input']
        formatted_example = f"Input:\n"
        formatted_example += "\n".join(" ".join(map(str, row)) for row in input_grid)
        formatted_example += "\n"
        examples.append(formatted_example)

    result += "\n".join(examples)
    return result, data['test'][0]['output']

def format_grid(input_list):
    return "\n".join(" ".join(map(str, row)) for row in input_list)

def main():
    parser = argparse.ArgumentParser(description="Run noise-based task processing.")
    
    parser.add_argument("--task_number", type=int, required=True, help="Select task number from available tasks.")
    parser.add_argument("--add_noise", action="store_true", help="Enable noise addition.")
    parser.add_argument("--num_cell_changes", type=float, default=0.0, help="Fraction of elements to change (e.g., 0.2 for 20%).")
    parser.add_argument("--noise_mode", choices=["input", "output"], default="input", help="Mode of noise application (input/output).")
    parser.add_argument("--num_noisy_inputs", type=int, default=1, help="Number of noisy inputs per output.")
    parser.add_argument("--num_noisy_outputs", type=int, default=1, help="Number of noisy outputs per input.")
    parser.add_argument("--num_trials", type=int, default=1, help="Number of trials to run (1-50).")
    
    args = parser.parse_args()

    # Task selection
    dir_path = "tasks"
    task_files = [file for file in os.listdir(dir_path) if file.endswith('.json')]
    
    if args.task_number < 1 or args.task_number > len(task_files):
        print("Invalid task number. Please select a valid task.")
        return
    
    selected_task = task_files[args.task_number - 1]
    file_path = os.path.join(dir_path, selected_task)
    
    input_text, target_output = process_json_and_format(file_path)
    
    print("Prompt without Noise:")
    print(input_text)
    print("Target Output:")
    print(format_grid(target_output))
    
    if args.add_noise and args.num_cell_changes > 0:
        noisy_prompt = add_noise_to_prompt(input_text, args.num_cell_changes, args.num_noisy_inputs, args.num_noisy_outputs, mode=args.noise_mode)
        print("Prompt with Noise:")
        print(noisy_prompt)
    
    trial_outputs = [generate_completion(input_text, args.num_cell_changes, args.num_noisy_inputs, args.num_noisy_outputs) for _ in range(args.num_trials)]
    
    # Normalize outputs
    formatted_target = format_grid(target_output)
    formatted_trials = [output.strip() for output in trial_outputs]
    
    correct_predictions = sum(1 for output in formatted_trials if output == formatted_target)
    
    print("Trial Results:")
    for i, output in enumerate(trial_outputs):
        print(f"Trial {i + 1}:\n{output}")
    
    print(f"Number of Correct Predictions: {correct_predictions}/{args.num_trials}")

if __name__ == "__main__":
    main()
