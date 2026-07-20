import requests
from bs4 import BeautifulSoup
import time
import random
import sqlite3

# user agent header is a text string sent by a client(you/computer) to a server to identify itself
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
response = requests.get('https://www.royalroad.com/fictions/rising-stars', headers = headers)

soup = BeautifulSoup(response.text, 'lxml')



# create database tables
'''
table 1: primary key: fiction_id,
columns: fiction_id, fiction_title, follower_count, rating, quality_rating



table 2: primary key: tag_id, 
columns: tag_id, tag_name


table 3(junction for many to many relationships): 
primary key: (tag_id, fiction_id)
columns: tag_id, fiction_id, fiction_title


'''

conn = sqlite3.connect('rr_fictions.db')
cursor = conn.cursor()


# fiction stats table
cursor.execute('''
  CREATE TABLE IF NOT EXISTS FICTIONS(
    fiction_id INTEGER PRIMARY KEY NOT NULL,
    fiction_title TEXT NOT NULL,
    follower_count INT NOT NULL,
    fiction_rating NUMERIC NOT NULL,
    quality_rating NUMERIC

  )
''')

# tag table
cursor.execute('''
  CREATE TABLE IF NOT EXISTS TAGS(
    tag_name TEXT PRIMARY KEY NOT NULL
  )
''')

# junction table
cursor.execute('''
  CREATE TABLE IF NOT EXISTS TAG_FIC_JUNCTION(
    tag_name TEXT NOT NULL,
    fiction_id INTEGER NOT NULL,
    fiction_title TEXT NOT NULL,

    PRIMARY KEY (tag_name, fiction_id),
    FOREIGN KEY (tag_name) REFERENCES TAGS(tag_name),
    FOREIGN KEY (fiction_id) REFERENCES FICTIONS(fiction_id)
  )
''')



# grab title, follower count, rating, tags all at once

fictions_result_set = soup.find_all('div', class_ = 'fiction-list-item row')
print(type(fictions_result_set))
print(len(fictions_result_set))


fiction_id_counter = 0
fiction_tag_dict = {}
tag_counter = 0

for fiction in fictions_result_set:

  #title
  title_tag_temp = fiction.find('h2', class_ = 'fiction-title')
  title = title_tag_temp.find('a').get_text()
  print(title)
  print(type(title))
  
  #link to fiction page
  temp_link = title_tag_temp.find('a')['href']
  fiction_page_link = 'https://www.royalroad.com' + temp_link
  print(fiction_page_link)
  
  #follower count
  follower_count_temp = fiction.find('i', class_ = 'fa fa-users')
  follower_count_str = follower_count_temp.find_next_sibling().get_text()
  
  follower_count = follower_count_str.replace(" Followers", "")
  follower_count = int(follower_count.replace(",", ""))
  print(follower_count)
  print(type(follower_count))
  
  #rating
  rating_temp = fiction.find('i', class_ = 'fa fa-star')
  rating = rating_temp.find_next_sibling()['title']
  rating = float(rating)
  print(rating)
  print(type(rating))
  
  
  # add fiction stats to fiction table
  cursor.execute(
    "INSERT INTO FICTIONS (fiction_id, fiction_title, follower_count, fiction_rating, quality_rating) VALUES (?,?,?,?,?)",
    (fiction_id_counter, title, follower_count, rating, 0)
  )
  
  
  
  #tags
  fiction_tags_temp = fiction.find('span', class_ = 'tags')
  fiction_tags_result_set = fiction_tags_temp.find_all('a')
  
  for tag in fiction_tags_result_set:
    # make a global dict of all tags
    # dont add to global dict or tag table if duplicate
    print(tag.get_text())
    tag_str = tag.get_text()
    
    if tag_str in fiction_tag_dict:
      print("duplicate tag")
      
    else: 
      fiction_tag_dict[tag_str] = tag_counter
      tag_counter += 1
      
      # add non duplicate tag to tags table
      cursor.execute(
        "INSERT INTO TAGS (tag_name) VALUES (?)",
        (tag_str,)
      )
      
    
    
    
    #add tag_name, fiction_id, fiction_title to juction table
    cursor.execute(
        "INSERT INTO TAG_FIC_JUNCTION (tag_name, fiction_id, fiction_title) VALUES (?,?,?)",
        (tag_str, fiction_id_counter, title)
      )
    
    


  conn.commit()
  time.sleep(random.uniform(2, 6))
  
  
  # #get chapter page from fiction page
  # '''Notes: Grabbing 3rd uploaded "chapter" of each fiction instead of 1 or 2 to account for
  # author's notes, prologues, character indexes, ect that are often found in the first 2
  # chapters of fictions on Royal Road'''
  # 
  # time.sleep(random.uniform(2, 5))
  # fp_response = requests.get(fiction_page_link, headers = headers)
  # soup_fp =  BeautifulSoup(fp_response.text, 'lxml')
  # 
  # chapters_result_set = soup_fp.find_all('tr', class_ = "chapter-row")
  # print(chapters_result_set[2])
  # 
  # chapter_link_temp = chapters_result_set[2].find('a')['href']
  # 
  # chapter_page_link = 'https://www.royalroad.com' + chapter_link_temp
  # print(chapter_page_link)
  # 
  
  # 
  # # get text from chapter page
  # '''Notes: make sure to work around the hidden tags with gibberish that 
  # Royal Road uses to throw off bots that steal content'''
  # 
  # time.sleep(random.uniform(2, 5))
  # chapter_response = requests.get(chapter_page_link, headers = headers)
  # soup_chapter = BeautifulSoup(chapter_response.text, 'lxml')
  # 
  # chapter_text_temp = soup_chapter.find('div', class_ = 'chapter-inner chapter-content')
  # 
  # #remove tag with piracy warning
  # piracy_phrases = ["Stolen content alert: this content belongs on Royal Road. Report any occurrences.",
  #                   "Unauthorized usage: this tale is on Amazon without the author's consent. Report any sightings.",
  #                   "This story originates from a different website. Ensure the author gets the support they deserve by reading it there.",
  #                   "This story has been stolen from Royal Road. If you read it on Amazon, please report it",
  #                   "Unauthorized usage: this narrative is on Amazon without the author's consent. Report any sightings.",
  #                   "This book was originally published on Royal Road. Check it out there for the real experience.",
  #                   "If you stumble upon this tale on Amazon, it's taken without the author's consent. Report it.",
  #                   "Unauthorized use: this story is on Amazon without permission from the author. Report any sightings.",
  #                   "If you find this story on Amazon, be aware that it has been stolen. Please report the infringement.",
  #                   "Support the author by searching for the original publication of this novel.",
  #                   "If you spot this tale on Amazon, know that it has been stolen. Report the violation.",
  #                   "This tale has been unlawfully obtained from Royal Road. If you discover it on Amazon, kindly report it.",
  #                   "This tale has been unlawfully lifted without the author's consent. Report any appearances on Amazon.",
  #                   "If you come across this story on Amazon, be aware that it has been stolen from Royal Road. Please report it.",
  #                   "Unauthorized use: this story is on Amazon without permission from the author. Report any sightings.",
  #                   "If you encounter this tale on Amazon, note that it's taken without the author's consent. Report it.",
  #                   "If you spot this narrative on Amazon, know that it has been stolen. Report the violation.",
  #                   ]
  # 
  # 
  # 
  # chapter_text = chapter_text_temp.get_text()
  #   
  # with open('chapter_text_temp.txt', 'w', encoding='utf-8') as f:
  #   f.write(chapter_text)
  # 





  fiction_id_counter += 1
  
  
  


# close connection to database
conn.close()








# for debugging:
'''
print(response.status_code) #http status code the server sends

#creates a "copy" of the webpage, 
#use it to see if the tags you're looking are in your request response
with open('page.html', 'w', encoding='utf-8') as f:
    f.write(response.text)

'''




