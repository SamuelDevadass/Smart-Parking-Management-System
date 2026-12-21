from concurrent import futures
import grpc
import hello_world_pb2
import hello_world_pb2_grpc


class GreetingServicer(hello_world_pb2_grpc.HelloWorldServicer):
    def Greeting(self, request, context):
        return hello_world_pb2.ResponsePayload(message=f"Hello {request.name}")


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    hello_world_pb2_grpc.add_HelloWorldServicer_to_server(GreetingServicer(), server)
    server.add_insecure_port("[::]:50051")
    server.start()
    server.wait_for_termination()


if __name__ == "__main__":
    serve()