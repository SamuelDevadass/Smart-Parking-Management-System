# GO-HUMA ARCHITECTURE

    my-go-project/
    ├── main.go            # Entry point (initializes DB, router, starts server)
    ├── handlers/          # Equivalent to FastAPI routers (HTTP layer)
    ├── services/          # Equivalent to FastAPI services (Business logic)
    ├── repositories/      # Equivalent to database/backend calls (Data access)
    └── models/            # Equivalent to Pydantic/SQLAlchemy models (Structs)

![architecture](image-1.png)

Define an input model for each handler
For get methods a Body struct tag is not necessary but for post or put methods a Body struct tag in the input is mandatory 

![alt text](image-2.png)

For request bodies (POST, PUT, PATCH): Huma looks specifically for a field named Body to map the incoming JSON payload. If you don't name it Body (or if you leave it flat at the top level), Huma assumes those fields are meant to come from the URL query string or path parameters instead, which is why nothing showed up in the JSON body section of your Swagger docs.

For GET requests: Since GET requests don't have a body by definition, you never use a Body struct. You just put your parameters (like path or query) directly on the input struct or let it be empty.

# GOLANG

- go mod init is like setting up your project environment or running pip init / initializing poetry.

- go get is essentially pip install.

- go slice is like python list but fixed element types unlike python list

- %v stands for "value" and is used with functions like fmt.Printf or fmt.Sprintf to inject variables into strings.

- map is like a dictionary but unordered so looping on a map is not possible

- In Go, %q stands for quoted string.

When you use %q in formatting functions like fmt.Sprintf or testing functions like t.Errorf, it takes whatever string or character you pass it and automatically wraps it in double quotes, safely escaping any special characters inside it.
For example:

If msg is Hello, Gladys, printing it with %v gives: Hello, Gladys

Printing it with %q gives: "Hello, Gladys"
Also, test functions take a pointer to the testing package's testing.T type as a parameter. You use this parameter's methods for reporting and logging from your test.

- While creating a go file, if its a standalone file that must run by itself or is the main entry point it must have the line package main

- the main func is the main entry exit point of that file

- use the joho/godotenv to to use .env files or os.Getenv if loading directly from OS

- run go mod init to create the go.mod file 

- after writing, run go mod tidy to update the mod file

- to compile :

1) run go build -o executable_name code_file.go
run ./executable_name.exe or just ./executable_name
2) run go build
this creates an executable of name same as the direectory 
run ./executable_name.exe or just executable_name
the go env looks for 1st @ so if pw contains @ write as %40 alwys use the codes for the special characters in the passwords


In Go, maps are reference types. When you declare single_row := make(map[string]string) outside of a loop and keep appending it, you aren't adding new items—you are appending references to the exact same map. By the time the loop finishes, every single item in your list will look like the very last row fetched.


# SUPABASE BLOB STORAGE

- Due to lack of official documentation support for Go, using the S3 compatible version instead (supabase is s3 compliant automatically)

- So get the S3 endpoint key, the access key and the seecret key
install the aws sdk to use s3 functionality in go

- use filepath.join for windows based paths (\)
- Use path.Join for linux based paths (/)

# SUPABASE 

- Always enable RLS
By turning RLS on only authenticated users with supabase credentials for service_key 
or connection string can use access the DB

- Use where clause for user credential based view separation instead of dynamic demand based views
on every run

- Parameterized query using $ or %s resolves SQLi but never pass raw strings or create query using a string like using fmt.Sprintf or {} as they can still create vulnerabilities to SQLi

- Supabase allows connection on port 6543 for pooling mode
The pooler maintains a small, reusable pool of actual database connections and shares them per transaction.

- Port 5432 (Supabase) is for a 1-to-1 dedicated connection which remains locked for the entire duration of the session, even while the client is just sitting idle or doing application-level work.

# LOCUST & LOAD TESTING

i. LoadTestShape Tick automatically increments users at the given rate at intervals

ii. Requests must be queued to maintain concurrency hence queue managers in phase 3 will be important and be the actual solution to scaling to thousands of users concurrently

**Why it scales:** It decouples ingress traffic from processing capacity. Even if 1,000 cars hit the gate simultaneously during a mall rush, the API layer never chokes; it safely buffers them in Redis, turning a chaotic traffic spike into an orderly, sequential processing queue.

# RAILWAY LOCUST LOAD TEST

**Load test, phase 1**

The original script was a fair "50 users finish their work" test, but it was too short and light for a comparison. The ramp reached about 40 users by 60s, and users waited 20 to 50s between sessions.
Fixes to the shape and wait: wait_time = between(1, 3), ramp to 50 over 50s, hold until 290s, then stop automatically.

**Why it failed**

The Python Detector has one global active flag. While a session is open, start returns 409.
A session got stuck open. Likely trigger: a 502 or a 2s frame timeout made the script return before /stop. Every later start then got 409.
The local run passed because frames were fast and one user at a time never collided.

**Final script fixes**

- A shared lock around start, frame, status and stop, with /stop in a finally, and the frame timeout raised to 30s.

- A test_start hook to clear a stuck session. Its line must use FullLifecycleParkingUser.host, because environment.host is None without --host.

- Restart the Python service before each run. The bill and entries timeouts (1s and 3s) may show failures that are only slowness.


# GOOSE

*"Goose is a database migration tool. Both a CLI and a library."*

*"Manage your database schema by creating incremental SQL changes or Go functions."*

**Setup Goose**

- Create a Makefile in the db directory
- Add env variable keys 
- Install make for windows : 

        winget install ezwinports.make
- For windows, ensure the Makefile begins with:     

        SHELL := powershell.exe
- Ensure there are no spaces between the key, = and value in the env file

**Create Goose sql file**
- Create a migrations directory in db
- Autocreate an sql file: 

        goose -dir migrations -s create db_schema sql

**Connect Goose to DB Instance**

- Move to db directory (containing Makefile)
- Connect to DB instance on localhost: 
    
        make db-status
- Connect to DB instance on Supabase:

        make supa-status

**Apply Goose commands**

- Localhost:

        make db-up
        make db-down

- Supabase:

        make supa-up
        make supa-down

- *Note: Ensure the DDL has create if not exists and on conflict do nothing to preserve data before applying the migrations*

- *Goose will not work on port 6543 for supabase pooling, use port 5432 ssl disabled*


# GRPC

- Developed by Google in 2016, gRPC is an innovative open-source framework that implements the Remote Procedure Call (RPC) protocol. 

**Mapping fastapi to grpc architecture:**

        - main.py               -->     server.py

        - routers/*.py          -->     *Servicer classes

        - app.include_router    -->     add_*Servicer_to_server(servicer, server)

        - pydantic schemas      -->     *.proto → *_pb2.py / *_pb2_grpc.py

        - services/*.py         -->     services/ *.py

        - Middlewares           -->     Interceptors + constructor injection


**Components of grpc server architecture**


**Folder Structure**

        backend_grpc/
        -   yolo_ocr.proto
        +---proto/
            -   __init__.py
            -   yolo_ocr_pb2_grpc.py    ]
            -   yolo_ocr_pb2.py         ] Autogenerated
            -   yolo_ocr_pb2.pyi        ]
        -   LicensePlateDetector.py
        -   server.py
        +---servicers/                  --> Routers
            -   detection.py
            -   video.py  
        +---services/                   --> Services
            -   detection.py
            -   video.py
        
- *Command to compile and autogenerate using proto in a sub directory:*

        python -m grpc_tools.protoc -I. --python_out=./proto --pyi_out=./proto --grpc_python_out=./proto ./yolo_ocr.proto     

- Each router in fastapi is transformed into an equivalent grpc-servicer

- Each endoint within a router is transformed into an equivalent remote procedure call (rpc)

- Each function in the endpoint is transformed into an equivalent service

- Every rpc in a service must take an input and output message even if those messages are empty
           
**Running the grpc server**:

- Compile the proto file:

Compile the proto file into a sub directory using the command: 

        python -m grpc_tools.protoc -I. --python_out=./proto --pyi_out=./proto --grpc_python_out=./proto ./yolo_ocr.proto

- Import Paths:

Ensure that the proto/ package is added to path in server.py:

        PROTO_DIR = Path(__file__).resolve().parent / "proto"
        if str(PROTO_DIR) not in sys.path:
        sys.path.insert(0, str(PROTO_DIR))

*This adds proto/ on the system path so servicers and autogenerated files dont have any confusing import statements or errors*

- Start the server:

Start the server using the command:

        python server.py

**Testing server using grpcui**:

- Installation:

Install the go library using the command: 

        go install github.com/fullstorydev/grpcui/cmd/grpcui@latest

- Start the grpc server

- Open the grpcui by binding to port 8080 using the command:
        
        grpcui -plaintext -import-path . -proto ./yolo_ocr.proto -port 8080 localhost:50051

*Note: Port number can be changed as per choice*

**To link grpc server to Go for RPC**:

i. Install protoc:

Windows: 

        winget install Google.Protobuf

Linux/MacOs:

ii. Install Go plugins:

        go install google.golang.org/protobuf/cmd/protoc-gen-go@latest

        go install google.golang.org/grpc/cmd/protoc-gen-go-grpc@latest

iii. Generate the proto files:

Navigate to backend_grpc/directory containing proto file.

Generate using the command: 

        python -m grpc_tools.protoc -I. --python_out=./proto --pyi_out=./proto --grpc_python_out=./proto ./yolo_ocr.proto

iv. Generate Go gRPC protobuf code: 

Navigate to backend_go/ directory containing go.mod file.

Generate using the command:

        protoc -I="..\backend_grpc" --go_out=. --go_opt=module=api.com --go-grpc_out=. --go-grpc_opt=module=api.com yolo_ocr.proto

v. Rebuild the Go backend

Navigate to backend_go/ directory containing go.mod file.

- Resolve dependencies:

        go mod tidy

- Rebuild:


        go build -o main.exe .







