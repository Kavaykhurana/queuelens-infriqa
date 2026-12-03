FROM eclipse-temurin:21-jdk AS build
WORKDIR /app
COPY QueueLens.java QueueLensTest.java ./
RUN javac QueueLens.java QueueLensTest.java && java -ea QueueLensTest
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /app/QueueLens*.class ./
COPY index.html ./
USER 65532:65532
EXPOSE 8080
CMD ["java","QueueLens"]
