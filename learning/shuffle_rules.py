#!/usr/bin/env python3
import random

def shuffle_rules():
    """
    Read rules from the input file, shuffle their order randomly,
    and write the shuffled rules to the output file.
    Input and output file paths are hardcoded.
    """
    # Hardcoded file paths
    input_file = "/home/zy/sler/sler_data/rules/timere/rules_rank.txt"
    output_file = "/home/zy/sler/sler_data/rules/timere/rules_mix2.txt"
    
    try:
        # Read the input file
        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Remove trailing whitespace and filter out empty lines
        rules = [line.rstrip() for line in lines if line.strip()]
        
        # Shuffle the rules randomly
        random.shuffle(rules)
        
        # Write the shuffled rules to the output file
        with open(output_file, 'w', encoding='utf-8') as f:
            for rule in rules:
                f.write(rule + '\n')
        
        print(f"Read {len(lines)} lines, shuffled {len(rules)} rules, wrote to {output_file}")
    
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found")
    except PermissionError:
        print(f"Error: Permission denied when accessing '{input_file}' or '{output_file}'")
    except Exception as e:
        print(f"Error: An unexpected error occurred: {str(e)}")

if __name__ == '__main__':
    shuffle_rules()