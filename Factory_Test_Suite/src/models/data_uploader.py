import yaml
import sys
import requests
import http
import json
from requests.structures import CaseInsensitiveDict
from http.client import responses
from datetime import datetime
import argparse
import os


class CloudConnector:
    '''Object for interfacing with Fleet Management API'''
    def __init__(self, device_id=None, mac=""):
        self.device_id = device_id
        self.mac = mac
        current_dir = os.path.dirname(os.path.abspath(__file__))

        # Construct the full path to the YAML file
        yaml_file_path = os.path.join(current_dir, "upload_config.yaml")

        stream = open(yaml_file_path, 'r')
        conf = yaml.safe_load(stream)
        self.url = conf.get('base_url')
        self.key = conf.get('api_key')
        self.hwRev = conf.get('hw_rev')
        self.fwRev = conf.get('fw_rev')
        self.testRev = conf.get('test_rev')
        self.location = conf.get('location')
        self.tester = conf.get('tested_by')
        stream.close()

    # Backwards compatibility property
    @property
    def mwid(self):
        return self.device_id
    
    @mwid.setter
    def mwid(self, value):
        self.device_id = value

    def pretty_print_POST(self, req):
        """
        At this point it is completely built and ready
        to be fired; it is "prepared".

        However pay attention at the formatting used in 
        this function because it is programmed to be pretty 
        printed and may differ from the actual request.
        """
        print('{}\n{}\r\n{}\r\n\r\n{}'.format(
            '-----------START-----------',
            req.method + ' ' + req.url,
            '\r\n'.join('{}: {}'.format(k, v) for k, v in req.headers.items()),
            req.body,
        ))


    def __rpost(self, endpoint, dataDict=None, files=None, form_data=None):
        headers = CaseInsensitiveDict()
        headers["X-API-KEY"] = self.key

        # Determine content type based on the provided arguments
        if files or form_data:
            # Content type will automatically be set to multipart/form-data
            # by requests when files are provided.
            data = form_data
        else:
            headers["Content-Type"] = "application/json"
            data = json.dumps(dataDict)

        try:
            # Create a Request object
            req = requests.Request('POST', self.url + endpoint, headers=headers, data=data, files=files)

            # Prepare the request
            prepared = req.prepare()

            # Call pretty_print_POST to see the request
            # self.pretty_print_POST(prepared)

            # Send the request
            resp = requests.session().send(prepared)
            
            # Print response
            print("Response:", resp.text)
            
            # Check for errors
            resp.raise_for_status()

        except requests.exceptions.HTTPError as errh:
            print ("Http Error:",errh)
            print("Response Content:", resp.content)
            # sys.exit(1)
        except requests.exceptions.ConnectionError as errc:
            print ("Error Connecting:",errc)
            # sys.exit(1)
        except requests.exceptions.Timeout as errt:
            print ("Timeout Error:",errt)
            # sys.exit(1)
        except requests.exceptions.RequestException as err:
            print ("OOps: Something Else",err)

        return resp


    def __rget(self, endpoint):
        headers = CaseInsensitiveDict()
        headers["Accept"] = "application/json"

        try:
            resp = requests.get(self.url+endpoint, headers=headers)
            resp.raise_for_status()
        except requests.exceptions.HTTPError as errh:
            print ("Http Error:",errh)
        except requests.exceptions.ConnectionError as errc:
            print ("Error Connecting:",errc)
        except requests.exceptions.Timeout as errt:
            print ("Timeout Error:",errt)
        except requests.exceptions.RequestException as err:
            print ("OOps: Something Else",err)
        
        return resp.json() 


    def upload_artifacts(self, filepath, labels):
        """
        Uploads a file with associated labels (metadata) to the specified endpoint.

        Parameters:
        - filepath: The path to the file to be uploaded
        - labels: A list of metadata items

        Returns:
        The HTTP response object.
        """
        endpoint = f"admin/wands/{self.device_id}/artifacts/upload"

        # The 'files' parameter allows you to attach files for upload.
        # In this case, we're uploading a single image file.
        with open(filepath, 'rb') as f:
            files = {'file': f}

            # The 'labels' are sent as regular form data
            data = {}
            for i, label in enumerate(labels):
                data[f'labels[{i}]'] = label

            try:
                # Now use __rpost to send the request
                resp = self.__rpost(endpoint, form_data=data, files=files)
                resp.raise_for_status()
                
            except requests.exceptions.HTTPError as errh:
                print("Http Error:", errh)
                print("Response Content:", resp.content)
                # sys.exit(1)
            except requests.exceptions.ConnectionError as errc:
                print("Error Connecting:", errc)
                # sys.exit(1)
            except requests.exceptions.Timeout as errt:
                print("Timeout Error:", errt)
                # sys.exit(1)
            except requests.exceptions.RequestException as err:
                print("OOps: Something Else", err)
                # sys.exit(1)

            if resp.status_code == 200:
                print("File upload complete")
                return 0
            else:
                print("File upload failed")
                return -1
            

    def postResult(self, isPassed, type, meta):
        testDate = datetime.now().strftime('%Y-%m-%dT%H:%M:%S.%f%z')
        resp = self.__rpost("wands/"+self.device_id+"/tests", {'isPassed':isPassed, 'testType': type, 'location':self.location, 
                                          'macAddress':self.mac, 'factoryVersion':self.testRev, 
                                          'firmwareVersion':self.fwRev, 'hardwareVersion':self.hwRev, 
                                          'metadata':meta, 'testedBy':self.tester, 'testedAt':testDate})
        http_status_code = resp.status_code  # Get the HTTP status code
        status_text = http.HTTPStatus(http_status_code).phrase  # Get the status text

        if http_status_code == 201:
          print("Test results posted")
          return 0
        else:
          print("Error! Status: " + str(http_status_code) + ": "  + status_text)
          return -1       


    def oqc_result(self, isPassed, meta={}):
        result = self.postResult(isPassed, "oqc", meta)
        return result


    def pcba_result(self, isPassed, meta={}):
        result = self.postResult(isPassed, "pcba", meta)
        return result
    
    def audio_result(self, isPassed, meta={}):
        result = self.postResult(isPassed, "acoustic", meta)
        return result
    
    def cam_result(self, isPassed, meta={}):
        result = self.postResult(isPassed, "camera", meta)
        return result
    
    def beam_result(self, isPassed, meta={}):
        result = self.postResult(isPassed, "smiley", meta)
        return result    


# Backwards compatibility alias
KibeamConn = CloudConnector


def main():
    parser = argparse.ArgumentParser(description="Upload artifacts or test results to cloud")
    parser.add_argument("--device_id", "--mwid", required=False, help="Device ID", dest="device_id")
    parser.add_argument("--type", required=True, help="<artifact | result>")
    # test result arguments
    parser.add_argument("--test", required=False, help="test type")
    parser.add_argument("--status", required=False, type=bool, help="test result")
    parser.add_argument("--meta", required=False, help="test meta data (in json format)")
    # artifact arguments
    parser.add_argument("--path", required=False, help="path to file to upload")
    parser.add_argument("--labels",required=False, help="labels for asset")
    args = parser.parse_args()

    if args.type == "artifact":
        if args.path == None:
            print("Error: path to file is required")
            # sys.exit(1)
        if args.labels == None:
            print("Error: labels are required")
            # sys.exit(1)
        labels = args.labels.split(",")
        conn = CloudConnector(device_id=args.device_id)
        result = conn.upload_artifacts(filepath=args.path, labels=labels)
        if result == 0:
            sys.exit(0)
    elif args.type == "result":
        if args.test == None:
            print("Error: test type is required")
            # sys.exit(1)
        if args.status == None:
            print("Error: test result is required")
            # sys.exit(1)
        meta = json.loads(args.meta)
        conn = CloudConnector(device_id=args.device_id)
        result = conn.postResult(args.status, args.test, meta)
        if result == 0:
            sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user. Cleaning up...")
        sys.exit(0)

