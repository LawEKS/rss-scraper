# Task

## Practical

Here is a long list of RSS Feeds: [Link](https:/about.fb.com/wp-content/uploads/2016/05/rss-urls-1.pdf). Build an RSS feed scraper (in Python) that can iterate through this list: extracting at most 5 article titles from each URL.

Below are some questions attached as well, feel free to just answer in free text or any other form that's convenient!

## Questions

1. What is a unit test? Write a pseudo-code for a unit-test for the rss feed scraper (just rough, doesn’t need to be super deep). Think about the library you’re using, the naming conventions, and also ease of use/speed
2. What data checks can you do upon first extraction to ensure your data is sane? What do 2 of these checks look like?
3. What are the limitations of the data that you have extracted? Are there any glaring biases upon first glance?
4. What stats/ML models can you use to extract information from the titles?

## Extra points for

- parallelising your downloading process
- writing at least 2 data checks and having some process around handling broken/problematic data
- writing at least 2 unit tests

## Answers

### 1. What is a unit test? Write a pseudo-code for a unit-test for the rss feed scraper

A unit test a program that runs your production code under controlled conditions and checks the behavior is as expected.

Depending on the problem a unit might be defined as a function, a class or a module.
Even an API endpoint or a screen in an frontend application, but these may be commonly referred to as integration tests.

#### pseudo-code

```
test scraper is able to extract titles from a valid RSS feed URL:
    given a valid RSS feed URL
    when the scraper is run on this URL
    then it should return a list of titles with length greater than 0 and less than or equal to 5
```

### 2. What data checks can you do upon first extraction to ensure your data is sane? What do 2 of these checks look like?

#### Is the the rss-url still valid

```
assert client.get(rss_url).status_code == 200
```

#### Is the downloaded content a valid RSS feed and has content?

```
assert len(parsed_rss_feed.entries) > 0
```

#### Are the rss-urls pointing to server side resources like localhost?

> I learnt about this when using Gemini to review my code.

If this service allowed users to submit their own PDFs it could have malicious urls pointing to the internal network in order to steal credentials.

### 3. What are the limitations of the data that you have extracted? Are there any glaring biases upon first glance?

Headlines can use strong language to grab attention. Which might make something mundane skew strongly towards positive or negative.

### 4. What stats/ML models can you use to extract information from the titles?

- Perform sentiment analysis on titles. (positive, neutral, negative)
- Aggregate sentiment across counties
