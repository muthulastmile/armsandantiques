# Feedback

## Upload file

`POST /feedback/upload-file/` uploads a file on the server. The request’s body should
be multipart-encoded and must have `file` field with the file content. Only `image/jpeg` 
and `image/png` types are allowed. Please note that uploaded file can be attached 
to a message only once.  

**Response** 201 Created

```json
{
  "id": "39f7d672-1d55-11e9-bcdb-720005f8"
}
```

## Topic list

Topic is used to determine which form is used. It can take the following values:

 - `contact_us`
 - `wire_transfer`
 - `sell_to_us`
 - `request_price`
 - `request_more_info` 

## Create message

`POST /feedback/new-message/`

**Request** 

```json
{
  "topic": "contact_us",
  "product": 1,
  "name": "John Smith",
  "email": "john@example.com",
  "message": "Hi!",
  "attachments": [
    "2ee836b2-1d57-11e9-803d-720005f826b0",
    "39f7d672-1d55-11e9-bcdb-720005f8"
  ]
}
```

The `product` field is only required for `request_price` and `request_more_info` topics.
