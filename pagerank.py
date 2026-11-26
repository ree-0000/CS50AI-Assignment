import os
import random
import re
import sys
import numpy as np

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    corpus = crawl(sys.argv[1])
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    """
    Parse a directory of HTML pages and check for links to other pages.
    Return a dictionary where each key is a page, and values are
    a list of all other pages in the corpus that are linked to by the page.
    """
    pages = dict()

    # Extract all links from HTML files
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}

    # Only include links to other pages in the corpus
    for filename in pages:
        pages[filename] = set(
            link for link in pages[filename]
            if link in pages
        )

    return pages


def transition_model(corpus, page, damping_factor):
    """
    Return a probability distribution over which page to visit next,
    given a current page.

    With probability `damping_factor`, choose a link at random
    linked to by `page`. With probability `1 - damping_factor`, choose
    a link at random chosen from all pages in the corpus.
    """
    output_list = dict()

    if len(corpus[page]) == 0:  # If the page has no outgoing links
        for page_x in corpus:
            output_list[page_x] = 1 / len(corpus)
        return output_list

    # Assign base probabilities for all pages
    for page_x in corpus:
        output_list[page_x] = (1 - damping_factor) / len(corpus)

    # Add probabilities for linked pages
    for linked_page in corpus[page]:
        output_list[linked_page] += damping_factor / len(corpus[page])

    return output_list


def sample_pagerank(corpus, damping_factor, n):
    """
    Return PageRank values for each page by sampling `n` pages
    according to transition model, starting with a page at random.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    count_dict = {page_x: 0 for page_x in corpus}

    # Choose a random page to start
    page = random.choice(list(corpus))
    count_dict[page] += 1

    # Sample over `n` iterations
    for _ in range(1, n):
        model = transition_model(corpus, page, damping_factor)
        page = np.random.choice(list(model.keys()), p=list(model.values()))
        count_dict[page] += 1

    # Normalize the counts to sum to 1
    return {page_x: count_dict[page_x] / n for page_x in corpus}


def iterate_pagerank(corpus, damping_factor):
    """
    Return PageRank values for each page by iteratively updating
    PageRank values until convergence.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    n = len(corpus)  # Number of pages
    iter_pr = {page: 1 / n for page in corpus}  # Initial rank values
    largest_diff = 1  # Initialize the largest difference

    def links_list(page):
        """Returns a list of pages that link to the given page."""
        return [page_x for page_x in corpus if page in corpus[page_x]]

    def iter_value(page):
        """Compute the next PageRank value for a page."""
        return (1 - damping_factor) / n + damping_factor * sum(
            iter_pr[page_x] / len(corpus[page_x]) for page_x in links_list(page)
        )

    # Iterate until PageRank values converge
    while largest_diff > 0.001:
        new_iter_pr = {page: iter_value(page) for page in corpus}
        largest_diff = max(abs(new_iter_pr[page] - iter_pr[page]) for page in corpus)
        iter_pr = new_iter_pr

    return iter_pr


if __name__ == "__main__":
    main()
