FROM eclipse-temurin:21-jdk AS build
WORKDIR /build
COPY ["CampusExpress_Evaluacion3  (1)/CampusExpress.java", "CampusExpress.java"]
RUN sed -i 's/new InetSocketAddress("127.0.0.1",port)/new InetSocketAddress("0.0.0.0",port)/' CampusExpress.java \
    && javac -encoding UTF-8 -d /build/classes CampusExpress.java

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /build/classes/ ./
COPY ["CampusExpress_Evaluacion3  (1)/web/", "./web/"]
CMD ["sh", "-c", "exec java CampusExpress \"${PORT:-8080}\""]
