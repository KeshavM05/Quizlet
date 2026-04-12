import re
import os

with open(r'd:\Programming\Quizlet\index.html', 'r', encoding='utf-8') as f:
    content = f.read()

def term_to_score(term_str):
    parts = term_str.strip().split()
    if len(parts) != 2:
        return 0
    term, year = parts
    try:
        year_num = int(year[2:])
    except:
        year_num = 0
    
    if term == 'Fall':
        t_score = 3
    elif term == 'Summer':
        t_score = 2
    elif term == 'Winter':
        t_score = 1
    else:
        t_score = 0
        
    return year_num * 10 + t_score

def format_term(term_str):
    parts = term_str.strip().split()
    if len(parts) != 2:
        return term_str
    term, year = parts
    term_char = term[0].upper()
    return f"{term_char}{year[2:]}"

def replace_occurrences(match):
    prefix = match.group(1)
    occ_string = match.group(2)
    suffix = match.group(3)
    
    terms = occ_string.split(',')
    # Sort terms descending by score
    terms_sorted = sorted(terms, key=term_to_score, reverse=True)
    
    # Format terms
    formatted_terms = [format_term(t) for t in terms_sorted]
    
    new_occ_string = ", ".join(formatted_terms)
    
    return f'{prefix}"{new_occ_string}"{suffix}'

# Regex to find occurrences inside apsc221Data
# Find the block first to avoid replacing everything
start_idx = content.find('const apsc221Data = [')
end_idx = content.find('];', start_idx)

if start_idx != -1 and end_idx != -1:
    apsc_block = content[start_idx:end_idx]
    
    # Replace occurrences in block
    new_apsc_block = re.sub(r'(occurrences:\s*)"(.*?)"(,|\s*})', replace_occurrences, apsc_block)
    
    content = content[:start_idx] + new_apsc_block + content[end_idx:]

# Now replace sortDeck
old_sort_deck = """    function sortDeck(order) {
        if (order === 'random') {
            shuffleArray(data);
        } else if (order === 'asc') {
            data.sort((a, b) => (a.freq || 1) - (b.freq || 1));
        } else if (order === 'desc') {
            data.sort((a, b) => (b.freq || 1) - (a.freq || 1));
        }"""

new_sort_deck = """    function getExamScore(occString) {
        if (!occString) return 0;
        const terms = occString.split(', ');
        if (terms.length === 0) return 0;
        const first = terms[0];
        const term = first.charAt(0);
        const year = parseInt(first.substring(1), 10);
        let termScore = 0;
        if (term === 'F') termScore = 3;
        else if (term === 'S') termScore = 2;
        else if (term === 'W') termScore = 1;
        return year * 10 + termScore;
    }

    function sortDeck(order) {
        if (order === 'random') {
            shuffleArray(data);
        } else if (order === 'asc') {
            data.sort((a, b) => {
                let freqDiff = (a.freq || 1) - (b.freq || 1);
                if (freqDiff !== 0) return freqDiff;
                return getExamScore(b.occurrences) - getExamScore(a.occurrences);
            });
        } else if (order === 'desc') {
            data.sort((a, b) => {
                let freqDiff = (b.freq || 1) - (a.freq || 1);
                if (freqDiff !== 0) return freqDiff;
                return getExamScore(b.occurrences) - getExamScore(a.occurrences);
            });
        }"""

content = content.replace(old_sort_deck, new_sort_deck)

with open(r'd:\Programming\Quizlet\index.html', 'w', encoding='utf-8') as f:
    f.write(content)
