import requests
from bs4 import BeautifulSoup
import time



# user agent header is a text string sent by a client(you/computer) to a server to identify itself
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
response = requests.get('https://www.royalroad.com/fictions/rising-stars', headers = headers)

soup = BeautifulSoup(response.text, 'lxml')



# grab title, follower count, rating, tags all at once

fictions_result_set = soup.find_all('div', class_ = 'fiction-list-item row')
print(type(fictions_result_set))
print(len(fictions_result_set))


for fiction in fictions_result_set:
  
  #title
  title_tag_temp = fiction.find('h2', class_ = 'fiction-title')
  title = title_tag_temp.find('a').get_text()
  print(title)
  
  #follower count
  follower_count_temp = fiction.find('i', class_ = 'fa fa-users')
  follower_count = follower_count_temp.find_next_sibling().get_text()
  print(follower_count)
  
  #rating
  rating_temp = fiction.find('i', class_ = 'fa fa-star')
  rating = rating_temp.find_next_sibling()['title']
  print(rating)
  
  #tags
  fiction_tags_temp = fiction.find('span', class_ = 'tags')
  fiction_tags_result_set = fiction_tags_temp.find_all('a')
  
  for tag in fiction_tags_result_set:
    print(tag.get_text())
  


# for the database:
'''
table 1: primary key: novel_id, novel_title, rating, follower_count, 
table 2: primary key: tag_id, novel id
'''


# for debugging:
'''
print(response.status_code) #http status code the server sends

#creates a "copy" of the webpage, 
#use it to see if the tags you're looking are in your request response
with open('page.html', 'w', encoding='utf-8') as f:
    f.write(response.text)

'''




