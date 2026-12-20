# Handle OAuth Authentication using API Gateway Pre-request Configuration

Article URL: https://support.optisigns.com/hc/en-us/articles/39080869746067-Handle-OAuth-Authentication-using-API-Gateway-Pre-request-Configuration

### In this article, we will explain how to set up a Pre-request to retrieve an OAuth 2.0 access token for connecting to an API using an API Gateway.

OptiSigns API Gateway allows for OAuth authentication via Pre-request. This gives users the capability to consume API that requires OAuth authentication or similar.

To get started, you'll need to set up an API request. Hover over **Account Name → More****→** Click **DataSources**:

From there, hit **Add Request**.

Create a **GET****Request** and input your API endpoint, then click **Pre-request:**

Within the Pre-request field, input the following code:

```
const body = {  
  "grant_type": "client_credentials",  
  "client_id": "<CLIENT_ID>",  
  "client_secret": "<CLIENT_SECRET>"  
  
};  
const params = Object.keys(body || {}).map((key) => {  
        return key + '=' + body[key];  
      }).join('&');  
  
const {data, headers} = await os.postRequest("<OAUTH_AUTHENTICATION_URL>", params,{headers: {'content-type': 'application/x-www-form-urlencoded'}});  
const token = 'Bearer' + data.access_token;  
os.context.set("request.headers.authorization", token);
```

**Notes:**

- "grant\_type": Use "client\_credentials" ., because "client\_credentials" is the grant type in OAuth for server-side integration without user interaction.
- <CLIENT\_ID> and <CLIENT\_SECRET> refers to the user's code for the API being accessed, this will need to be provided by the user.
- <OAUTH\_AUTHENTICATION\_URL> refers to the URL the access token is being retrieved from. This URL will need to be provided by the user.

Now configure the **Header**:

With this and the rest of the required fields filled out, you've properly configured your Pre-request. Hitting **Run Test** should return a **200 OK** Response.

If so, hit **Save**to finish your API Request.

---

## Related Articles

- [Integrating Point-of-Sale (POS) Systems to Build Digital Menu Boards with OptiSync](https://support.optisigns.com/hc/en-us/articles/31860170199955?ref=related)
- [How to Integrate API and Publish API Data via OptiSync](https://support.optisigns.com/hc/en-us/articles/22875592994195?ref=related)
- [How to Set Up Dynamic Data Mapping with OptiSync](https://support.optisigns.com/hc/en-us/articles/29217646663187?ref=related)
- [How to Use Toast API Data with OptiSigns](https://support.optisigns.com/hc/en-us/articles/31113088917907?ref=related)

### That's all!

If you have any additional questions, concerns, or any feedback about OptiSigns, feel free to reach out to our support team at [support@optisigns.com](mailto:support@optisigns.com).

Article URL: https://support.optisigns.com/hc/en-us/articles/39080869746067-Handle-OAuth-Authentication-using-API-Gateway-Pre-request-Configuration
