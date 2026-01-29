#!/bin/bash

USER_ID=1640352425772032001      
curl --request GET 'https://api.twitter.com/2/users/USER_ID/tweets' --header 'Authorization: Bearer $BEARER_TOKEN'

    
