package com.esprit.microservice.candidat.exception;

public class JobServiceUnavailableException extends RuntimeException {
    public JobServiceUnavailableException() {
        super("Job service is unavailable. Start the Job microservice on port 8082.");
    }
}
