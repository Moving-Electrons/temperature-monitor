# Helper file
import adafruit_requests
import ssl
#import time


try:
    from secrets import secrets
except ImportError:
    print("Post secrets are kept in secrets.py, please add them there!")
    raise


class Post:

    def __init__(self, pool):

        self.requests = adafruit_requests.Session(pool, ssl.create_default_context())
        return



    def adafruit(self, username, key, feed, data, retry_times):
        '''
        Sends data to Adafruit.IO
        
        Parameter:
        feed: Adafruit.IO feed.
        data: Value to post. float.
        retry_times: number of times to retry before continuing. Integer.

        '''

        result = False

        # Tries several times to post to Adafruit. If it fails after so many times
        # it just continues. Adafruit.IO seems to have issues after a couple of 
        # days posting data to it.
        t = 1
        while t <= retry_times:
            try:            
                print('Posting data to adafruit.io... ')
                
                payload = {"value": data}
                response = self.requests.post(
                    "https://io.adafruit.com/api/v2/"
                    + username
                    + "/feeds/"
                    + feed
                    + "/data",
                    json=payload,
                    headers={"X-AIO-KEY": key},
                )
                print(f'Adafruit.io response: {response.json()}')
                response.close()
                print('OK')
                result = True
                break

            except Exception as e:
                print(f"Failed to post data to Adafruit.IO\nError: {e}\nTried {t} of {retry_times} times.")
                #time.sleep(2)
                t += 1
                continue
                
        return result


#todo: delete code below
'''
def boolean_homebridge(sensor, state, retry_times):
    #Sends data to Homebridge.
    #Parameter:
    #sensor: sensor ID as defined on the Homebridge configuration file. String.
    #state: can be either 'true' or 'false'.
    #retry_times: number of times to retry before continuing. Integer.

    result = False

    # Tries several times to post. If it fails after so many times
    # it just continues. 
    t = 1
    while t <= retry_times:
        try:
            print('Posting boolean data to Homebridge... ')
            
            payload = f"http://{secrets['server_ip']}/?accessoryId={sensor}&state={state}"
            response = requests.get(payload)
            print(f'Homebridge response: {response.json()}')
            response.close()
            print('OK')
            result = True
            break

        #except (ValueError, RuntimeError) as e:
        except Exception as e:
            print(f'Failed to post boolean to homebridge\nError: {e}')
            print(f'Tried {t} of {retry_times} times.')
            #time.sleep(2)
            t += 1
            continue

    return result

def numeric_homebridge(sensor, value, retry_times):
    #Sends numeric value to Homebridge.
    #Parameter:
    #sensor: sensor ID as defined on the Homebridge configuration file. String.
    #value: numeric value. Float or Int.
    #retry_times: number of times to retry before continuing. Integer.

    result = False

    # Tries several times to post. If it fails after so many times
    # it just continues. 
    t = 1
    while t <= retry_times: 
        try:
            print('Posting numeric data to Homebridge... ')
            
            payload = f"http://{secrets['server_ip']}/?accessoryId={sensor}&value={value}"
            response = requests.get(payload)
            print(f'Homebridge response: {response.json()}')
            response.close()
            print('OK')
            result = True
            break

        #except (ValueError, RuntimeError) as e:
        except Exception as e:
            print(f'Failed to post numeric to homebridge\nError: {e}')
            print(f'Tried {t} of {retry_times} times.')
            #time.sleep(2)
            t += 1
            continue
            
    return result

'''
