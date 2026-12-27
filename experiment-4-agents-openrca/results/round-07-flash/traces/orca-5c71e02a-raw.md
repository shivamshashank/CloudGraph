# orca-5c71e02a, raw

- System: ts
- True cause: ts-user-service (network_loss)
- Cost: $0.0215 for 24 calls, 30.8 s

| Try | Said | Right service | Right fault type |
|---|---|---|---|
| 1 | ts-user-service (network_delay) | yes | no |
| 2 | ts-auth-service (request_delay) | no | no |
| 3 | ts-user-service (request_delay) | yes | no |

## What users noticed

Users report slow or failing requests on ts-ui-dashboard. Page 1: 7 requests before, none after. Page 2: 0.0% failing before, 0.0% after; 90% finished within 0.0894 s before, 0.3 s after. Page 3: 0.0% failing before, 0.0% after; 90% finished within 0.0312 s before, 0.0279 s after

## Evidence shown (379 lines)

```text
log [ts-admin-basic-info-service] INFO [modifyContacts][Modify Contacts by admin][Contacts name:King Saul Kling] (similar lines: 0 before, 1 after) (at 1777653894)
log [ts-admin-order-service] INFO [deleteOrder][Delete Order Other][trainNumber doesn't starts With G or D] (similar lines: 3 before, 10 after) (at 1777653918)
log [ts-admin-route-service] ERROR [deleteRoute][response response][Delete error][response code: 200] (similar lines: 4 before, 13 after) (at 1777653903)
log [ts-admin-route-service] INFO [deleteRoute][Delete route][route id: <ID>] (similar lines: 4 before, 12 after) (at 1777653903)
log [ts-admin-route-service] ERROR [getAllRoutes][receive response][Get routes error][response code: 200] (similar lines: 21 before, 22 after) (at 1777653900)
log [ts-admin-route-service] ERROR [createAndModifyRoute][receive response][Get status error][response code: 200] (similar lines: 16 before, 9 after) (at 1777653896)
log [ts-admin-travel-service] INFO [addTravel][Add travel][trip id: D270, train type name: DongCheOne, form station shijiazhuang to station shijiazhuang,beijing,suzhou, login id: <TOKEN>] (similar lines: 4 before, 15 after) (at 1777653868)
log [ts-admin-travel-service] WARN [getRouteByRouteId][Get Route By Id Failed][Fail msg: No content with the routeId] (similar lines: 5 before, 15 after) (at 1777653868)
log [ts-admin-user-service] INFO UPDATE USER: UserDto(userId=<ID>, userName=RqLRVfW, password=DoSkLEoLLMBZkHHyfJTnmqdaHZKcDWRwxdFqfXtLaJPBbvHIcN, gender=1, documentType=0, documentNum=348329767042747, email=CSXtKRx@ePfFGVq.top) (similar lines: 0 before, 1 after) (at 1777653882)
log [ts-assurance-service] INFO [getAllAssuranceType][Get Assurance Type] (similar lines: 6 before, 4 after) (at 1777653871)
log [ts-auth-service] INFO [checkUserCreateInfo][Check user create info][userId: <ID>, userName: TZQQSoe] (similar lines: 17 before, 28 after) (at 1777653867)
log [ts-basic-service] INFO [checkStationsExists][Check Stations Exists][stationNames: [suzhou, jiaxingnan]] (similar lines: 0 before, 9 after) (at 1777653984)
log [ts-basic-service] WARN [getRoutesByRouteIds][Get Route By Ids Failed][Fail msg: No content with the routeIds] (similar lines: 113 before, 207 after) (at 1777653867)
log [ts-config-service] INFO [queryAll][Query all configs] (similar lines: 28 before, 22 after) (at 1777653879)
log [ts-consign-service] INFO [findByAccountId][Find consign by account id][id: <ID>] (similar lines: 44 before, 42 after) (at 1777653890)
log [ts-consign-service] WARN [queryByOrderId][No Content according to orderId][orderId: <ID>] (similar lines: 3 before, 1 after) (at 1777653935)
log [ts-contacts-service] INFO [Contacts modifyContacts][Modify Contacts] ContactsId: <ID> (similar lines: 2 before, 6 after) (at 1777653894)
log [ts-delivery-service] INFO [process][Receive delivery object][delivery object: {}]Delivery(id=null, orderId=<ID>, foodName=Vegetable soup, storeName=null, stationName=null) (similar lines: 1 before, 1 after) (at 1777653935)
log [ts-food-service] INFO [getAllFood][get All Food with info][data:2026-05-01 start:suzhou end:shanghai tripid:G1237] (similar lines: 8 before, 4 after) (at 1777653910)
log [ts-order-other-service] INFO [updateOrder][Admin Update Order][Order Info:Order(id=<ID>, boughtDate=2023-02-15, travelDate=2026-05-31 16:44:42, travelTime=11:06:42, accountId=<ID>, contactsName=Dr. Regan Ullrich, documentType=0, contactsDocumentNumber=DocumentNumber_One, trainNumber=Z938, coachNumber=6, seatClass=2, seatNumber= (similar lines: 0 before, 1 after) (at 1777653882)
log [ts-order-service] INFO [updateOrder][Admin Update Order][Order Info:Order(id=<ID>, boughtDate=2022-10-12, travelDate=2026-05-25 16:47:15, travelTime=15:45:36, accountId=<ID>, contactsName=Lord Demarcus Carroll, documentType=0, contactsDocumentNumber=DocumentNumber_One, trainNumber=D087, coachNumber=6, seatClass=2, seatNum (similar lines: 0 before, 1 after) (at 1777654035)
log [ts-order-service] ERROR [create][Order Create Fail][Order already exists][OrderId: <ID>] (similar lines: 3 before, 4 after) (at 1777653910)
log [ts-order-service] WARN [getSoldTickets][Seat][Left ticket info is empty][seat from date: 2026-05-11, train number: G1237] (similar lines: 49 before, 5 after) (at 1777653935)
log [ts-preserve-service] ERROR [preserve][Step 4][Do Order][Create Order Fail][OrderId: <ID>, Reason: Order already exist] (similar lines: 1 before, 2 after) (at 1777653981)
log [ts-preserve-service] INFO [preserve][Preserve Account order][from suzhou to shanghai at 2026-05-24] (similar lines: 3 before, 3 after) (at 1777653871)
log [ts-price-service] INFO [findByRouteIdAndTrainType][Query price][routeId and Train Type: [<ID>:GaoTieTwo]] (similar lines: 3 before, 4 after) (at 1777653871)
log [ts-price-service] WARN [findAllPriceConfig][Find all price config warn][No Content] (similar lines: 31 before, 25 after) (at 1777653867)
log [ts-route-plan-service] INFO [searchQuickestResult][Get Quickest Routes][From: nanjing, To: shanghaihongqiao, Num: 5, Date: 2026-05-28] (similar lines: 42 before, 34 after) (at 1777653893)
log [ts-route-service] INFO [deleteRoute][Delete route][RouteId: <ID>] (similar lines: 4 before, 14 after) (at 1777653903)
log [ts-route-service] ERROR [getRouteById][Find route error][Route not found][RouteIds: [<ID>, <ID>, <ID>, <ID>, <ID>]] (similar lines: 110 before, 197 after) (at 1777653867)
log [ts-route-service] ERROR [getRouteById][Find route error][Route not found][RouteId: <ID>] (similar lines: 186 before, 265 after) (at 1777653868)
log [ts-seat-service] INFO [getLeftTicketOfInterval][Get Order tickets result][result is <200 OK OK,Response(status=1, msg=Success, data=LeftTicketInfo{soldTickets=[Ticket(seatNo=170610265, startStation=suzhou, destStation=shanghai)]}),[Vary:"Origin", "Access-Control-Request-Method", "Access-Control-Request-Headers", X-Conten (similar lines: 0 before, 8 after) (at 1777654021)
log [ts-seat-service] INFO [distributeSeat][Left ticket info][info is : Response(status=1, msg=Success, data=LeftTicketInfo{soldTickets=[Ticket(seatNo=1113278306, startStation=suzhou, destStation=shanghai)]})] (similar lines: 3 before, 3 after) (at 1777653981)
log [ts-seat-service] INFO [getLeftTicketOfInterval][Get Order tickets result][result is <200 OK OK,Response(status=1, msg=Success, data=LeftTicketInfo{soldTickets=[Ticket(seatNo=1113278306, startStation=suzhou, destStation=shanghai)]}),[Vary:"Origin", "Access-Control-Request-Method", "Access-Control-Request-Headers", X-Conte (similar lines: 14 before, 9 after) (at 1777653980)
log [ts-seat-service] INFO [getLeftTicketOfInterval][Get Order tickets result][result is <200 OK OK,Response(status=0, msg=Order is Null., data=null),[Vary:"Origin", "Access-Control-Request-Method", "Access-Control-Request-Headers", X-Content-Type-Options:"nosniff", X-XSS-Protection:"0", Cache-Control:"no-cache, no-store, max (similar lines: 38 before, 7 after) (at 1777653871)
log [ts-security-service] INFO [check][Max][Max In One Hour: 2147483647 Max Not Use: 2147483647] (similar lines: 8 before, 4 after) (at 1777653871)
log [ts-station-food-service] INFO [Food Map Service][Get FoodStores By StationNames] (similar lines: 8 before, 4 after) (at 1777653871)
log [ts-station-service] ERROR [create][Create station error][Already exists][StationId: <ID>] (similar lines: 3 before, 7 after) (at 1777653893)
log [ts-station-service] INFO [create][Create station][name: nanjing_new] (similar lines: 4 before, 7 after) (at 1777653893)
log [ts-train-food-service] INFO [Food Map Service][Get TrainFoods By TripId] (similar lines: 14 before, 4 after) (at 1777653871)
log [ts-train-service] INFO [retrieveByName][Retrieve train][TrainTypeName: DongCheOne] (similar lines: 164 before, 350 after) (at 1777653868)
log [ts-train-service] ERROR [update][Update train error][Train not found][TrainTypeId: <ID>] (similar lines: 3 before, 6 after) (at 1777653879)
log [ts-train-service] ERROR [create][Create train error][Train already exists][TrainTypeId: <ID>] (similar lines: 4 before, 6 after) (at 1777653879)
log [ts-travel-plan-service] WARN [getMinStation][Get min stations trip warn][Route Plan Result Units: No Content] (similar lines: 50 before, 43 after) (at 1777653882)
log [ts-travel-plan-service] WARN [getCheapest][Get cheapest trip warn][Route Plan Result Units: No Content] (similar lines: 51 before, 42 after) (at 1777653879)
log [ts-travel-plan-service] INFO [getCheapest][Search Cheapest][start: taiyuan,end: nanjing,time: 2026-05-31] (similar lines: 55 before, 43 after) (at 1777653879)
log [ts-travel-plan-service] WARN [getQuickest][Get quickest trip warn][Route Plan Result Units: No Content] (similar lines: 47 before, 35 after) (at 1777653893)
log [ts-travel-service] INFO [getRouteByRouteId][Get Route By Id][Routes Response is : Response(status=0, msg=No content with the routeId, data=null)] (similar lines: 115 before, 125 after) (at 1777653868)
log [ts-travel2-service] ERROR [getRouteByRouteId][Get Route By Id Fail][Route not found][RouteId: <ID>] (similar lines: 61 before, 131 after) (at 1777653868)
log [ts-travel2-service] INFO [adminQueryAll][Admin query all trips] (similar lines: 14 before, 26 after) (at 1777653868)
log [ts-user-service] INFO [updateUser][Update user][UserId: <ID>] (similar lines: 8 before, 14 after) (at 1777653882)
log [ts-verification-code-service] INFO [verifyCode][receivedCode: 0DW5EW] (similar lines: 0 before, 1 after) (at 1777653879)
log [ts-verification-code-service] WARN [verifyCode][Verify code warn][Cookie not found][Path Info: null] (similar lines: 1517 before, 1251 after) (at 1777653879)
log [ts-verification-code-service] WARN [verifyCode][Get image code warn][Code not found][CookieId: 296C9D25292B4532AFC835DB98FC3706] (similar lines: 1517 before, 1251 after) (at 1777653879)
metric mysql_cpu: mean 0.02225 in the 5min before 1777653866, 0.02335 in the 5min after
metric mysql_mem: mean 3.888e+08 in the 5min before 1777653866, 3.89e+08 in the 5min after
metric ts-admin-user-service_cpu: mean 0.01853 in the 5min before 1777653866, 0.01934 in the 5min after
metric ts-admin-order-service_latency-50: mean 0.009075 in the 5min before 1777653866, 0.008154 in the 5min after
metric ts-admin-order-service_latency-90: mean 0.01341 in the 5min before 1777653866, 0.01181 in the 5min after
metric ts-admin-route-service_workload: mean 0.09332 in the 5min before 1777653866, 0.2074 in the 5min after
metric ts-admin-route-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-admin-route-service_latency-50: mean 0.01278 in the 5min before 1777653866, 0.01238 in the 5min after
metric ts-admin-route-service_latency-90: mean 0.016 in the 5min before 1777653866, 0.01362 in the 5min after
metric ts-admin-travel-service_workload: mean 0.13 in the 5min before 1777653866, 0.3245 in the 5min after
metric ts-admin-travel-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-admin-travel-service_latency-50: mean 0.04893 in the 5min before 1777653866, 0.04016 in the 5min after
metric ts-admin-travel-service_latency-90: mean 0.06253 in the 5min before 1777653866, 0.04582 in the 5min after
metric ts-admin-user-service_mem: mean 4.792e+08 in the 5min before 1777653866, 4.947e+08 in the 5min after
metric ts-admin-user-service_workload: mean 0.27 in the 5min before 1777653866, 0.5486 in the 5min after
metric ts-admin-user-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-admin-user-service_latency-50: mean 0.00801 in the 5min before 1777653866, 0.009602 in the 5min after
metric ts-admin-user-service_latency-90: mean 0.08706 in the 5min before 1777653866, 0.0858 in the 5min after
metric ts-assurance-service_workload: mean 0.04666 in the 5min before 1777653866, 0.02007 in the 5min after
metric ts-assurance-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-assurance-service_latency-50: mean 0.004804 in the 5min before 1777653866, 0.004143 in the 5min after
metric ts-assurance-service_latency-90: mean 0.009683 in the 5min before 1777653866, 0.004749 in the 5min after
metric ts-auth-service_workload: mean 2.956 in the 5min before 1777653866, 5.383 in the 5min after
metric ts-auth-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-assurance-service_cpu: mean 0.005385 in the 5min before 1777653866, 0.003122 in the 5min after
metric ts-auth-service_latency-50: mean 0.07462 in the 5min before 1777653866, 0.07402 in the 5min after
metric ts-auth-service_latency-90: mean 0.07556 in the 5min before 1777653866, 0.07444 in the 5min after
metric ts-basic-service_workload: mean 1.247 in the 5min before 1777653866, 2.389 in the 5min after
metric ts-basic-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-basic-service_latency-50: mean 0.0126 in the 5min before 1777653866, 0.009629 in the 5min after
metric ts-basic-service_latency-90: mean 0.01803 in the 5min before 1777653866, 0.01129 in the 5min after
metric ts-cancel-service_workload: mean 0.006666 in the 5min before 1777653866, 0.006691 in the 5min after
metric ts-cancel-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-cancel-service_latency-50: mean 0.01058 in the 5min before 1777653866, 0.01152 in the 5min after
metric ts-cancel-service_latency-90: mean 0.01058 in the 5min before 1777653866, 0.01152 in the 5min after
metric ts-assurance-service_mem: mean 6.887e+08 in the 5min before 1777653866, 6.908e+08 in the 5min after
metric ts-config-service_workload: mean 0.6766 in the 5min before 1777653866, 0.3178 in the 5min after
metric ts-config-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-config-service_latency-50: mean 0.002848 in the 5min before 1777653866, 0.002783 in the 5min after
metric ts-config-service_latency-90: mean 0.004686 in the 5min before 1777653866, 0.004148 in the 5min after
metric ts-consign-price-service_workload: mean 0.009999 in the 5min before 1777653866, 0 in the 5min after
metric ts-consign-service_workload: mean 0.09666 in the 5min before 1777653866, 0.2676 in the 5min after
metric ts-consign-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-consign-service_latency-50: mean 0.006666 in the 5min before 1777653866, 0.005098 in the 5min after
metric ts-consign-service_latency-90: mean 0.007853 in the 5min before 1777653866, 0.006495 in the 5min after
metric ts-contacts-service_workload: mean 0.2266 in the 5min before 1777653866, 0.2208 in the 5min after
metric ts-auth-service_cpu: mean 0.7924 in the 5min before 1777653866, 0.7327 in the 5min after
metric ts-contacts-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-contacts-service_latency-50: mean 0.005914 in the 5min before 1777653866, 0.005721 in the 5min after
metric ts-contacts-service_latency-90: mean 0.006911 in the 5min before 1777653866, 0.007101 in the 5min after
metric ts-delivery-service_workload: mean 0.03333 in the 5min before 1777653866, 0.01338 in the 5min after
metric ts-delivery-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-delivery-service_latency-50: mean 0.000101 in the 5min before 1777653866, 0.0001124 in the 5min after
metric ts-delivery-service_latency-90: mean 0.005778 in the 5min before 1777653866, 0.005473 in the 5min after
metric ts-food-service_workload: mean 0.11 in the 5min before 1777653866, 0.03345 in the 5min after
metric ts-food-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-food-service_latency-50: mean 0.01094 in the 5min before 1777653866, 0.02645 in the 5min after
metric ts-auth-service_mem: mean 5.874e+08 in the 5min before 1777653866, 6.049e+08 in the 5min after
metric ts-food-service_latency-90: mean 0.02943 in the 5min before 1777653866, 0.02748 in the 5min after
metric ts-inside-payment-service_workload: mean 0.01666 in the 5min before 1777653866, 0.01004 in the 5min after
metric ts-inside-payment-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-inside-payment-service_latency-50: mean 0.02216 in the 5min before 1777653866, 0.009854 in the 5min after
metric ts-inside-payment-service_latency-90: mean 0.02226 in the 5min before 1777653866, 0.009854 in the 5min after
metric ts-order-other-service_workload: mean 1.533 in the 5min before 1777653866, 2.101 in the 5min after
metric ts-order-other-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-order-other-service_latency-50: mean 0.001991 in the 5min before 1777653866, 0.001717 in the 5min after
metric ts-order-other-service_latency-90: mean 0.003556 in the 5min before 1777653866, 0.002889 in the 5min after
metric ts-order-service_workload: mean 1.986 in the 5min before 1777653866, 3.101 in the 5min after
metric ts-avatar-service_cpu: mean 0.002417 in the 5min before 1777653866, 0.002579 in the 5min after
metric ts-order-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-order-service_latency-50: mean 0.003327 in the 5min before 1777653866, 0.002674 in the 5min after
metric ts-order-service_latency-90: mean 0.004549 in the 5min before 1777653866, 0.004051 in the 5min after
metric ts-preserve-service_workload: mean 0.05333 in the 5min before 1777653866, 0.02342 in the 5min after
metric ts-preserve-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-preserve-service_latency-50: mean 0.1185 in the 5min before 1777653866, 0.0919 in the 5min after
metric ts-preserve-service_latency-90: mean 0.133 in the 5min before 1777653866, 0.114 in the 5min after
metric ts-price-service_workload: mean 0.2733 in the 5min before 1777653866, 0.174 in the 5min after
metric ts-price-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-price-service_latency-50: mean 0.005436 in the 5min before 1777653866, 0.005198 in the 5min after
metric ts-avatar-service_mem: mean 1.879e+08 in the 5min before 1777653866, 1.88e+08 in the 5min after
metric ts-price-service_latency-90: mean 0.006102 in the 5min before 1777653866, 0.00545 in the 5min after
metric ts-route-plan-service_workload: mean 0.7933 in the 5min before 1777653866, 0.8263 in the 5min after
metric ts-route-plan-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-route-plan-service_latency-50: mean 0.03657 in the 5min before 1777653866, 0.03166 in the 5min after
metric ts-route-plan-service_latency-90: mean 0.04965 in the 5min before 1777653866, 0.03543 in the 5min after
metric ts-route-service_workload: mean 4.03 in the 5min before 1777653866, 6.564 in the 5min after
metric ts-route-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-route-service_latency-50: mean 0.001967 in the 5min before 1777653866, 0.001482 in the 5min after
metric ts-route-service_latency-90: mean 0.008406 in the 5min before 1777653866, 0.009192 in the 5min after
metric ts-seat-service_workload: mean 0.43 in the 5min before 1777653866, 0.2041 in the 5min after
metric ts-basic-service_cpu: mean 0.0521 in the 5min before 1777653866, 0.02343 in the 5min after
metric ts-seat-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-seat-service_latency-50: mean 0.007693 in the 5min before 1777653866, 0.006672 in the 5min after
metric ts-seat-service_latency-90: mean 0.0107 in the 5min before 1777653866, 0.009417 in the 5min after
metric ts-security-service_workload: mean 0.04666 in the 5min before 1777653866, 0.03345 in the 5min after
metric ts-security-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-security-service_latency-50: mean 0.01802 in the 5min before 1777653866, 0.01634 in the 5min after
metric ts-security-service_latency-90: mean 0.01976 in the 5min before 1777653866, 0.01815 in the 5min after
metric ts-station-food-service_workload: mean 0.03666 in the 5min before 1777653866, 0.03345 in the 5min after
metric ts-station-food-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-station-food-service_latency-50: mean 0.009077 in the 5min before 1777653866, 0.008545 in the 5min after
metric ts-basic-service_mem: mean 4.769e+08 in the 5min before 1777653866, 5.002e+08 in the 5min after
metric ts-station-food-service_latency-90: mean 0.009422 in the 5min before 1777653866, 0.009046 in the 5min after
metric ts-station-service_workload: mean 1.99 in the 5min before 1777653866, 2.138 in the 5min after
metric ts-station-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-station-service_latency-50: mean 0.001881 in the 5min before 1777653866, 0.001448 in the 5min after
metric ts-station-service_latency-90: mean 0.00284 in the 5min before 1777653866, 0.001966 in the 5min after
metric ts-train-food-service_workload: mean 0.1433 in the 5min before 1777653866, 0.02007 in the 5min after
metric ts-train-food-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-train-food-service_latency-50: mean 0.006197 in the 5min before 1777653866, 0.006717 in the 5min after
metric ts-train-food-service_latency-90: mean 0.00695 in the 5min before 1777653866, 0.006957 in the 5min after
metric ts-train-service_workload: mean 2.733 in the 5min before 1777653866, 5.684 in the 5min after
metric ts-admin-basic-info-service_cpu: mean 0.02717 in the 5min before 1777653866, 0.01431 in the 5min after
metric ts-cancel-service_cpu: mean 0.001804 in the 5min before 1777653866, 0.002151 in the 5min after
metric ts-train-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-train-service_latency-50: mean 0.001771 in the 5min before 1777653866, 0.001323 in the 5min after
metric ts-train-service_latency-90: mean 0.002705 in the 5min before 1777653866, 0.00181 in the 5min after
metric ts-travel-plan-service_workload: mean 0.6299 in the 5min before 1777653866, 0.7326 in the 5min after
metric ts-travel-plan-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-travel-plan-service_latency-50: mean 0.04491 in the 5min before 1777653866, 0.03554 in the 5min after
metric ts-travel-plan-service_latency-90: mean 0.1037 in the 5min before 1777653866, 0.0397 in the 5min after
metric ts-travel-service_workload: mean 1.09 in the 5min before 1777653866, 1.382 in the 5min after
metric ts-travel-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-travel-service_latency-50: mean 0.01736 in the 5min before 1777653866, 0.01366 in the 5min after
metric ts-cancel-service_mem: mean 4.584e+08 in the 5min before 1777653866, 4.625e+08 in the 5min after
metric ts-travel-service_latency-90: mean 0.02429 in the 5min before 1777653866, 0.01768 in the 5min after
metric ts-travel2-service_workload: mean 1.4 in the 5min before 1777653866, 1.522 in the 5min after
metric ts-travel2-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-travel2-service_latency-50: mean 0.01608 in the 5min before 1777653866, 0.01404 in the 5min after
metric ts-travel2-service_latency-90: mean 0.02198 in the 5min before 1777653866, 0.01708 in the 5min after
metric ts-ui-dashboard_workload: mean 14.41 in the 5min before 1777653866, 26.06 in the 5min after
metric ts-ui-dashboard_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-ui-dashboard_latency-50: mean 0.003632 in the 5min before 1777653866, 0.002917 in the 5min after
metric ts-ui-dashboard_latency-90: mean 0.07531 in the 5min before 1777653866, 0.07422 in the 5min after
metric ts-user-service_workload: mean 2.706 in the 5min before 1777653866, 5.048 in the 5min after
metric ts-config-service_cpu: mean 0.01569 in the 5min before 1777653866, 0.006713 in the 5min after
metric ts-user-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-user-service_latency-50: mean 0.001753 in the 5min before 1777653866, 0.001335 in the 5min after
metric ts-user-service_latency-90: mean 0.002715 in the 5min before 1777653866, 0.001506 in the 5min after
metric ts-verification-code-service_workload: mean 6.706 in the 5min before 1777653866, 11.07 in the 5min after
metric ts-verification-code-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-verification-code-service_latency-50: mean 0.0009582 in the 5min before 1777653866, 0.000833 in the 5min after
metric ts-verification-code-service_latency-90: mean 0.00114 in the 5min before 1777653866, 0.0008883 in the 5min after
metric ts-config-service_mem: mean 6.028e+08 in the 5min before 1777653866, 6.134e+08 in the 5min after
metric ts-consign-price-service_cpu: mean 0.002664 in the 5min before 1777653866, 0.002217 in the 5min after
metric ts-consign-price-service_mem: mean 5.197e+08 in the 5min before 1777653866, 5.204e+08 in the 5min after
metric ts-consign-service_cpu: mean 0.01608 in the 5min before 1777653866, 0.009294 in the 5min after
metric ts-consign-service_mem: mean 5.67e+08 in the 5min before 1777653866, 5.763e+08 in the 5min after
metric ts-contacts-service_cpu: mean 0.01783 in the 5min before 1777653866, 0.009147 in the 5min after
metric ts-contacts-service_mem: mean 5.597e+08 in the 5min before 1777653866, 5.638e+08 in the 5min after
metric ts-admin-basic-info-service_mem: mean 4.762e+08 in the 5min before 1777653866, 4.865e+08 in the 5min after
metric ts-delivery-service_cpu: mean 0.001992 in the 5min before 1777653866, 0.001289 in the 5min after
metric ts-delivery-service_mem: mean 5.334e+08 in the 5min before 1777653866, 5.342e+08 in the 5min after
metric ts-execute-service_cpu: mean 0.001313 in the 5min before 1777653866, 0.001163 in the 5min after
metric ts-execute-service_mem: mean 4.346e+08 in the 5min before 1777653866, 4.344e+08 in the 5min after
metric ts-food-delivery-service_cpu: mean 0.001665 in the 5min before 1777653866, 0.001634 in the 5min after
metric ts-food-delivery-service_mem: mean 5.281e+08 in the 5min before 1777653866, 5.286e+08 in the 5min after
metric ts-food-service_cpu: mean 0.008531 in the 5min before 1777653866, 0.00298 in the 5min after
metric ts-food-service_mem: mean 5.629e+08 in the 5min before 1777653866, 5.649e+08 in the 5min after
metric ts-inside-payment-service_cpu: mean 0.002819 in the 5min before 1777653866, 0.001995 in the 5min after
metric ts-inside-payment-service_mem: mean 5.428e+08 in the 5min before 1777653866, 5.442e+08 in the 5min after
metric ts-admin-order-service_cpu: mean 0.01404 in the 5min before 1777653866, 0.01235 in the 5min after
metric ts-news-service_cpu: mean 1.556e-05 in the 5min before 1777653866, 1.55e-05 in the 5min after
metric ts-news-service_mem: mean 7.717e+06 in the 5min before 1777653866, 7.717e+06 in the 5min after
metric ts-notification-service_cpu: mean 0.002064 in the 5min before 1777653866, 0.002244 in the 5min after
metric ts-notification-service_mem: mean 5.144e+08 in the 5min before 1777653866, 5.142e+08 in the 5min after
metric ts-order-other-service_cpu: mean 0.02931 in the 5min before 1777653866, 0.02105 in the 5min after
metric ts-order-other-service_mem: mean 5.799e+08 in the 5min before 1777653866, 5.844e+08 in the 5min after
metric ts-order-service_cpu: mean 0.03571 in the 5min before 1777653866, 0.0213 in the 5min after
metric ts-order-service_mem: mean 6.154e+08 in the 5min before 1777653866, 6.156e+08 in the 5min after
metric ts-payment-service_cpu: mean 0.001555 in the 5min before 1777653866, 0.001278 in the 5min after
metric ts-payment-service_mem: mean 6.356e+08 in the 5min before 1777653866, 6.357e+08 in the 5min after
metric ts-admin-order-service_mem: mean 4.429e+08 in the 5min before 1777653866, 4.482e+08 in the 5min after
metric ts-preserve-other-service_cpu: mean 0.001603 in the 5min before 1777653866, 0.001315 in the 5min after
metric ts-preserve-other-service_mem: mean 4.291e+08 in the 5min before 1777653866, 4.292e+08 in the 5min after
metric ts-preserve-service_cpu: mean 0.007079 in the 5min before 1777653866, 0.002315 in the 5min after
metric ts-preserve-service_mem: mean 5.949e+08 in the 5min before 1777653866, 5.969e+08 in the 5min after
metric ts-price-service_cpu: mean 0.01696 in the 5min before 1777653866, 0.006914 in the 5min after
metric ts-price-service_mem: mean 5.517e+08 in the 5min before 1777653866, 5.52e+08 in the 5min after
metric ts-rebook-service_cpu: mean 0.001135 in the 5min before 1777653866, 0.001067 in the 5min after
metric ts-rebook-service_mem: mean 4.07e+08 in the 5min before 1777653866, 4.07e+08 in the 5min after
metric ts-route-plan-service_cpu: mean 0.02587 in the 5min before 1777653866, 0.01763 in the 5min after
metric ts-route-plan-service_mem: mean 4.639e+08 in the 5min before 1777653866, 4.7e+08 in the 5min after
metric ts-admin-route-service_cpu: mean 0.01432 in the 5min before 1777653866, 0.008567 in the 5min after
metric ts-route-service_cpu: mean 0.0509 in the 5min before 1777653866, 0.04916 in the 5min after
metric ts-route-service_mem: mean 6.082e+08 in the 5min before 1777653866, 6.127e+08 in the 5min after
metric ts-seat-service_cpu: mean 0.01063 in the 5min before 1777653866, 0.003099 in the 5min after
metric ts-seat-service_mem: mean 4.915e+08 in the 5min before 1777653866, 4.925e+08 in the 5min after
metric ts-security-service_cpu: mean 0.005127 in the 5min before 1777653866, 0.002811 in the 5min after
metric ts-security-service_mem: mean 5.476e+08 in the 5min before 1777653866, 5.5e+08 in the 5min after
metric ts-station-food-service_cpu: mean 0.004639 in the 5min before 1777653866, 0.001876 in the 5min after
metric ts-station-food-service_mem: mean 5.585e+08 in the 5min before 1777653866, 5.608e+08 in the 5min after
metric ts-station-service_cpu: mean 0.0357 in the 5min before 1777653866, 0.01905 in the 5min after
metric ts-station-service_mem: mean 5.397e+08 in the 5min before 1777653866, 5.548e+08 in the 5min after
metric ts-admin-route-service_mem: mean 4.498e+08 in the 5min before 1777653866, 4.571e+08 in the 5min after
metric ts-ticket-office-service_cpu: mean 3.268e-06 in the 5min before 1777653866, 2.548e-06 in the 5min after
metric ts-ticket-office-service_mem: mean 9.268e+07 in the 5min before 1777653866, 9.268e+07 in the 5min after
metric ts-train-food-service_cpu: mean 0.006925 in the 5min before 1777653866, 0.002118 in the 5min after
metric ts-train-food-service_mem: mean 5.908e+08 in the 5min before 1777653866, 5.926e+08 in the 5min after
metric ts-train-service_cpu: mean 0.04833 in the 5min before 1777653866, 0.03438 in the 5min after
metric ts-train-service_mem: mean 5.885e+08 in the 5min before 1777653866, 5.926e+08 in the 5min after
metric ts-travel-plan-service_cpu: mean 0.02254 in the 5min before 1777653866, 0.01436 in the 5min after
metric ts-travel-plan-service_mem: mean 4.351e+08 in the 5min before 1777653866, 4.379e+08 in the 5min after
metric ts-travel-service_cpu: mean 0.04425 in the 5min before 1777653866, 0.02557 in the 5min after
metric ts-travel-service_mem: mean 6.328e+08 in the 5min before 1777653866, 6.389e+08 in the 5min after
metric ts-admin-travel-service_cpu: mean 0.01331 in the 5min before 1777653866, 0.01141 in the 5min after
metric ts-travel2-service_cpu: mean 0.04283 in the 5min before 1777653866, 0.03267 in the 5min after
metric ts-travel2-service_mem: mean 5.862e+08 in the 5min before 1777653866, 5.917e+08 in the 5min after
metric ts-ui-dashboard_cpu: mean 0.01885 in the 5min before 1777653866, 0.01793 in the 5min after
metric ts-ui-dashboard_mem: mean 3.352e+07 in the 5min before 1777653866, 3.339e+07 in the 5min after
metric ts-user-service_cpu: mean 0.04532 in the 5min before 1777653866, 0.03752 in the 5min after
metric ts-user-service_mem: mean 6.194e+08 in the 5min before 1777653866, 6.245e+08 in the 5min after
metric ts-verification-code-service_cpu: mean 0.04278 in the 5min before 1777653866, 0.02688 in the 5min after
metric ts-verification-code-service_mem: mean 4.47e+08 in the 5min before 1777653866, 4.607e+08 in the 5min after
metric ts-voucher-service_cpu: mean 0.0002537 in the 5min before 1777653866, 0.0002495 in the 5min after
metric ts-voucher-service_mem: mean 4.034e+07 in the 5min before 1777653866, 4.034e+07 in the 5min after
metric ts-admin-travel-service_mem: mean 5.638e+08 in the 5min before 1777653866, 5.739e+08 in the 5min after
metric ts-wait-order-service_cpu: mean 0.001528 in the 5min before 1777653866, 0.001295 in the 5min after
metric ts-wait-order-service_mem: mean 5.157e+08 in the 5min before 1777653866, 5.156e+08 in the 5min after
metric ts2_cpu: mean 0.003538 in the 5min before 1777653866, 0.003191 in the 5min after
metric ts2_mem: mean 1.348e+08 in the 5min before 1777653866, 1.35e+08 in the 5min after
metric ts-admin-basic-info-service_workload: mean 0.8366 in the 5min before 1777653866, 1.114 in the 5min after
metric ts-admin-basic-info-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
metric ts-admin-basic-info-service_latency-50: mean 0.006892 in the 5min before 1777653866, 0.005502 in the 5min after
metric ts-admin-basic-info-service_latency-90: mean 0.01017 in the 5min before 1777653866, 0.008893 in the 5min after
metric ts-admin-order-service_workload: mean 0.1633 in the 5min before 1777653866, 0.3345 in the 5min after
metric ts-admin-order-service_error: mean 0 in the 5min before 1777653866, 0 in the 5min after
call [ts-admin-basic-info-service -> ts-config-service] 0.0% failing before, 0.0% after; 90% finished within 0.00674 s before, 0.00595 s after
call [ts-admin-basic-info-service -> ts-contacts-service] 0.0% failing before, 0.0% after; 90% finished within 0.00834 s before, 0.00777 s after
call [ts-admin-basic-info-service -> ts-price-service] 0.0% failing before, 0.0% after; 90% finished within 0.00625 s before, 0.00588 s after
call [ts-admin-basic-info-service -> ts-station-service] 0.0% failing before, 0.0% after; 90% finished within 0.00414 s before, 0.00335 s after
call [ts-admin-basic-info-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00332 s before, 0.00264 s after
call [ts-admin-order-service -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00598 s before, 0.00486 s after
call [ts-admin-order-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.00455 s before, 0.00419 s after
call [ts-admin-route-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00864 s before, 0.00949 s after
call [ts-admin-route-service -> ts-station-service] 0.0% failing before, 0.0% after; 90% finished within 0.00319 s before, 0.00282 s after
call [ts-admin-travel-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.0018 s before, 0.00155 s after
call [ts-admin-travel-service -> ts-station-service] 0.0% failing before, 0.0% after; 90% finished within 0.00326 s before, 0.00294 s after
call [ts-admin-travel-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00143 s before, 0.00137 s after
call [ts-admin-travel-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0254 s before, 0.0216 s after
call [ts-admin-travel-service -> ts-travel2-service] 0.0% failing before, 0.0% after; 90% finished within 0.0282 s before, 0.0207 s after
call [ts-admin-user-service -> ts-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.0834 s before, 0.0839 s after
call [ts-assurance-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000327 s before, 0.000227 s after
call [ts-auth-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000267 s before, 0.00026 s after
call [ts-auth-service -> ts-verification-code-service] 0.0% failing before, 0.0% after; 90% finished within 0.00114 s before, 0.000943 s after
call [ts-basic-service -> ts-price-service] 0.0% failing before, 0.0% after; 90% finished within 0.00647 s before, 0.00536 s after
call [ts-basic-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00331 s before, 0.00269 s after
call [ts-basic-service -> ts-station-service] 0.0% failing before, 0.0% after; 90% finished within 0.00391 s before, 0.00282 s after
call [ts-basic-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00384 s before, 0.00274 s after
call [ts-cancel-service -> ts-inside-payment-service] no requests before, 1 after with 0.0% failing
call [ts-cancel-service -> ts-user-service] no requests before, 1 after with 0.0% failing
call [ts-config-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000303 s before, 0.000285 s after
call [ts-consign-price-service -> mysql] 3 requests before, none after
call [ts-consign-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000957 s before, 0.00213 s after
call [ts-contacts-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000386 s before, 0.000784 s after
call [ts-delivery-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000343 s before, 0.000283 s after
call [ts-food-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000348 s before, 0.000362 s after
call [ts-food-service -> ts-delivery-service] 0.0% failing before, 0.0% after; 90% finished within 0.000161 s before, 0.000176 s after
call [ts-food-service -> ts-station-food-service] 0.0% failing before, 0.0% after; 90% finished within 0.00996 s before, 0.00965 s after
call [ts-food-service -> ts-train-food-service] 0.0% failing before, 0.0% after; 90% finished within 0.00714 s before, 0.00705 s after
call [ts-food-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0062 s before, 0.00446 s after
call [ts-inside-payment-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000694 s before, 0.00032 s after
call [ts-inside-payment-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.00448 s before, 0.00353 s after
call [ts-order-other-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000354 s before, 0.00033 s after
call [ts-order-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.0017 s before, 0.0016 s after
call [ts-preserve-service -> ts-assurance-service] 0.0% failing before, 0.0% after; 90% finished within 0.00982 s before, 0.00458 s after
call [ts-preserve-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.0146 s before, 0.0143 s after
call [ts-preserve-service -> ts-contacts-service] 5 requests before, none after
call [ts-preserve-service -> ts-food-service] 0.0% failing before, 0.0% after; 90% finished within 0.0378 s before, 0.0376 s after
call [ts-preserve-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.0384 s before, 0.00539 s after
call [ts-preserve-service -> ts-seat-service] 0.0% failing before, 0.0% after; 90% finished within 0.039 s before, 0.0148 s after
call [ts-preserve-service -> ts-security-service] 0.0% failing before, 0.0% after; 90% finished within 0.0196 s before, 0.0177 s after
call [ts-preserve-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0456 s before, 0.0148 s after
call [ts-preserve-service -> ts-user-service] 4 requests before, none after
call [ts-price-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000356 s before, 0.000304 s after
call [ts-route-plan-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00593 s before, 0.00607 s after
call [ts-route-plan-service -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0218 s before, 0.0168 s after
call [ts-route-plan-service -> ts-travel2-service] 0.0% failing before, 0.0% after; 90% finished within 0.0219 s before, 0.0162 s after
call [ts-route-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000104 s before, 9.66e-05 s after
call [ts-seat-service -> ts-config-service] 0.0% failing before, 0.0% after; 90% finished within 0.00383 s before, 0.00298 s after
call [ts-seat-service -> ts-order-other-service] 16 requests before, none after
call [ts-seat-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.00385 s before, 0.00336 s after
call [ts-security-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000318 s before, 0.000324 s after
call [ts-security-service -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00254 s before, 0.00201 s after
call [ts-security-service -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.00581 s before, 0.00524 s after
call [ts-station-food-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000318 s before, 0.000312 s after
call [ts-station-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000352 s before, 0.000322 s after
call [ts-train-food-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000337 s before, 0.000299 s after
call [ts-train-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000297 s before, 0.000275 s after
call [ts-travel-plan-service -> ts-route-plan-service] 0.0% failing before, 0.0% after; 90% finished within 0.0752 s before, 0.0366 s after
call [ts-travel-plan-service -> ts-seat-service] 0.0% failing before, 0.0% after; 90% finished within 0.00927 s before, 0.00803 s after
call [ts-travel-plan-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00231 s before, 0.0016 s after
call [ts-travel-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000281 s before, 0.00024 s after
call [ts-travel-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.0161 s before, 0.0124 s after
call [ts-travel-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00209 s before, 0.00179 s after
call [ts-travel-service -> ts-seat-service] 0.0% failing before, 0.0% after; 90% finished within 0.013 s before, 0.0155 s after
call [ts-travel-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00213 s before, 0.00166 s after
call [ts-travel2-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000276 s before, 0.000233 s after
call [ts-travel2-service -> ts-basic-service] 0.0% failing before, 0.0% after; 90% finished within 0.0153 s before, 0.0116 s after
call [ts-travel2-service -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00189 s before, 0.00154 s after
call [ts-travel2-service -> ts-seat-service] 18 requests before, none after
call [ts-travel2-service -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.0017 s before, 0.00141 s after
call [ts-ui-dashboard -> ts-admin-basic-info-service] 0.0% failing before, 0.0% after; 90% finished within 0.0107 s before, 0.00941 s after
call [ts-ui-dashboard -> ts-admin-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.0135 s before, 0.0126 s after
call [ts-ui-dashboard -> ts-admin-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.0155 s before, 0.015 s after
call [ts-ui-dashboard -> ts-admin-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0654 s before, 0.0459 s after
call [ts-ui-dashboard -> ts-admin-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.0867 s before, 0.0865 s after
call [ts-ui-dashboard -> ts-assurance-service] 0.0% failing before, 0.0% after; 90% finished within 0.00496 s before, 0.00462 s after
call [ts-ui-dashboard -> ts-auth-service] 0.0% failing before, 0.0% after; 90% finished within 0.0757 s before, 0.0746 s after
call [ts-ui-dashboard -> ts-cancel-service] no requests before, 2 after with 0.0% failing
call [ts-ui-dashboard -> ts-consign-service] 0.0% failing before, 0.0% after; 90% finished within 0.00926 s before, 0.00703 s after
call [ts-ui-dashboard -> ts-contacts-service] 0.0% failing before, 0.0% after; 90% finished within 0.00668 s before, 0.00557 s after
call [ts-ui-dashboard -> ts-food-service] 0.0% failing before, 0.0% after; 90% finished within 0.0315 s before, 0.0279 s after
call [ts-ui-dashboard -> ts-order-other-service] 0.0% failing before, 0.0% after; 90% finished within 0.00267 s before, 0.00211 s after
call [ts-ui-dashboard -> ts-order-service] 0.0% failing before, 0.0% after; 90% finished within 0.00468 s before, 0.00386 s after
call [ts-ui-dashboard -> ts-preserve-service] 0.0% failing before, 0.0% after; 90% finished within 0.122 s before, 0.0923 s after
call [ts-ui-dashboard -> ts-route-service] 0.0% failing before, 0.0% after; 90% finished within 0.00935 s before, 0.00999 s after
call [ts-ui-dashboard -> ts-train-service] 0.0% failing before, 0.0% after; 90% finished within 0.00331 s before, 0.00234 s after
call [ts-ui-dashboard -> ts-travel-plan-service] 0.0% failing before, 0.0% after; 90% finished within 0.107 s before, 0.0396 s after
call [ts-ui-dashboard -> ts-travel-service] 0.0% failing before, 0.0% after; 90% finished within 0.0204 s before, 0.0158 s after
call [ts-ui-dashboard -> ts-travel2-service] 0.0% failing before, 0.0% after; 90% finished within 0.0239 s before, 0.0166 s after
call [ts-ui-dashboard -> ts-user-service] 0.0% failing before, 0.0% after; 90% finished within 0.00238 s before, 0.00166 s after
call [ts-ui-dashboard -> ts-verification-code-service] 0.0% failing before, 0.0% after; 90% finished within 0.0015 s before, 0.00109 s after
call [ts-user-service -> mysql] 0.0% failing before, 0.0% after; 90% finished within 0.000315 s before, 0.000293 s after
call [ts-user-service -> ts-auth-service] 0.0% failing before, 0.0% after; 90% finished within 0.077 s before, 0.282 s after
```

## Try 1

**monitoring agent** at 03:32:49: 2.19 s, 17101 tokens in (0 cached), 313 out, $0.00275, status 200, stop

```json
{"finding": "No service shows a fault signature in the metrics. All error rates are 0.0% before and after, and CPU/memory are flat or slightly lower across every service (e.g. ts-ui-dashboard latency-90 0.07531 s before vs 0.07422 s after; ts-ui-dashboard_error mean 0 in both windows). The only notable change is on the call ts-user-service -> ts-auth-service, whose 90th-percentile time rose from 0.077 s before to 0.282 s after, while ts-auth-service's own latency stayed normal (latency-90 0.07556 s before vs 0.07444 s after) and its calls to mysql and ts-verification-code-service were unchanged. That points to delay at ts-user-service or on the path between the two rather than at ts-auth-service. Also worth noting: ts-consign-price-service_workload dropped to 0 and call [ts-consign-price-service -> mysql] went from 3 requests before to none after, though its CPU and memory readings continue, so the service was still running. The reported ts-ui-dashboard symptom (0.0894 s -> 0.3 s for page 1, 7 requests before and none after) is not visible in the aggregated ts-ui-dashboard metrics, which show lower latency after the incident time; the per-page requests are too few to show in the aggregates.", "confidence": 0.55}
```

**deployments agent** at 03:32:49: 2.74 s, 17101 tokens in (0 cached), 392 out, $0.00280, status 200, stop

```json
{"finding": "No deployment-level fault is visible: every service that reported CPU/memory readings in the 5 min before 1777653866 also reports them in the 5 min after, so no service disappeared or restarted (no missing readings, no readiness gaps). All error metrics stayed at 0.0 across the window, and no service shows a restart signature or a post-incident resource collapse. The only anomaly in my area is at the transport boundary rather than in any deployment: call [ts-user-service -> ts-auth-service] degraded from 0.0% failing with 90% within 0.077 s before to 0.0% failing with 90% within 0.282 s after, while ts-auth-service's own metrics stayed flat (latency-90 0.07556 s before vs 0.07444 s after, error 0, cpu 0.7924 vs 0.7327) and ts-ui-dashboard -> ts-auth-service actually improved (0.0757 s vs 0.0746 s). That points to a caller-side/network or connection-pool issue on ts-user-service's path to ts-auth-service, not to a deployment change in ts-auth-service. Secondary note: ts-consign-price-service's workload drops to 0 after the incident (cpu 0.002664 vs 0.002217, mem 5.197e+08 vs 5.204e+08 still present, so it is running, just no longer called), and several call edges stop receiving traffic (ts-preserve-service -> ts-contacts-service, ts-preserve-service -> ts-user-service, ts-seat-service -> ts-order-other-service, ts-travel2-service -> ts-seat-service) with no corresponding errors, consistent with a load/traffic shift rather than a deployment failure.", "confidence": 0.7}
```

**logs agent** at 03:32:49: 2.9 s, 17100 tokens in (0 cached), 506 out, $0.00287, status 200, stop

```json
{"finding": "No log-level fault signature in my area. The log volume changes are broad traffic-related shifts, not errors localized to one service: error/warn lines rise in several services after 1777653866 (e.g. ts-route-service 'Route not found' 186 before/265 after and 110 before/197 after; ts-travel2-service 'Route not found' 61 before/131 after; ts-basic-service 'Get Route By Ids Failed' 113 before/207 after; ts-train-service 'Train already exists' 4 before/6 after; ts-order-service 'Order already exists' 3 before/4 after), while many other services' workloads also roughly double (ts-ui-dashboard 14.41 to 26.06, ts-auth-service 2.956 to 5.383, ts-train-service 2.733 to 5.684, ts-user-service 2.706 to 5.048). The only log line pointing at a specific call path is ts-user-service -> ts-auth-service, which rose from 90% within 0.077 s before to 0.282 s after (0.0% failing both periods), while ts-auth-service's own latency stayed flat (latency-90 0.07556 before vs 0.07444 after) and ts-user-service's own latency improved (latency-90 0.002715 to 0.001506); that pattern suggests the delay is in ts-user-service's calls to ts-auth-service rather than in ts-auth-service itself. Supporting detail: several callers stop reaching some callees after the incident time (ts-seat-service -> ts-order-other-service 16 requests before, none after; ts-travel2-service -> ts-seat-service 18 before, none after; ts-preserve-service -> ts-contacts-service 5 before, none after; ts-preserve-service -> ts-user-service 4 before, none after; ts-consign-price-service -> mysql 3 before, none after), and ts-order-service 'Left ticket info is empty' drops from 49 before to 5 after. No service disappears from CPU/memory readings, and no error counters are non-zero in any metric. Overall the logs show a traffic-rerouting/load shift plus a new slow ts-user-service -> ts-auth-service path, not a clear crash or error storm.", "confidence": 0.55}
```

**security agent** at 03:33:50: 2.06 s, 17095 tokens in (0 cached), 275 out, $0.00273, status 200, stop

```json
{"finding": "Authentication, permissions, and credentials appear normal. ts-auth-service shows no errors (0.0% before and after), stable 50th-percentile latency (0.07462 s before, 0.07402 s after), and its calls to ts-verification-code-service improved slightly (0.00114 s to 0.000943 s at p90). ts-verification-code-service itself has no errors and lower latency after, with the 'Cookie not found' / 'Code not found' warnings proportionally unchanged (1517 before vs 1251 after, roughly tracking the reduced request volume). ts-security-service shows 0.0% failures and latency improving from 0.01976 s to 0.01815 s at p90. No login failures, token rejections, or permission-denied spikes are visible. The one notable authentication-adjacent signal is the call [ts-user-service -> ts-auth-service], which slowed from 0.077 s to 0.282 s at p90, but it had no failures and ts-auth-service's own latency and error metrics stayed flat, so this looks like a caller-side or network effect rather than an auth-service credential/permission fault. Nothing in this area explains the user-reported ts-ui-dashboard symptom.", "confidence": 0.62}
```

**logs agent** at 03:33:50: 2.56 s, 17100 tokens in (16896 cached), 316 out, $0.00027, status 200, stop

```json
{"finding": "No log evidence in my area points to a fault. Log lines across services show no error burst or new error type at 1777653866; the ERROR/WARN lines that grow after the onset (e.g. ts-route-service 'Find route error][Route not found' 186 before / 265 after and 110 before / 197 after, ts-basic-service 'Get Route By Ids Failed' 113 before / 207 after, ts-travel2-service 'Get Route By Id Fail][Route not found' 61 before / 131 after, ts-travel-service 'No content with the routeId' 115 before / 125 after) are the same pre-existing 'not found' messages that were already frequent before, and simply scale with the roughly doubled request volume (ts-ui-dashboard_workload 14.41 before -> 26.06 after, ts-route-service_workload 4.03 -> 6.564, ts-train-service 2.733 -> 5.684, ts-auth-service 2.956 -> 5.383, ts-basic-service 1.247 -> 2.389, ts-user-service 2.706 -> 5.048, ts-verification-code-service 6.706 -> 11.07). No service shows CPU/memory loss or a disappearance from metrics; all services keep reporting cpu/mem after the onset. Nothing in the logs indicates which service is at fault.", "confidence": 0.6}
```

**deployments agent** at 03:33:50: 2.56 s, 17101 tokens in (16896 cached), 370 out, $0.00030, status 200, stop

```json
{"finding": "No deployment-level anomaly is evident: every service in the system still reports CPU and memory readings after 1777653866, so none disappeared or was restarted out of existence. There are no readiness or restart indicators in the evidence, and no service has 'no CPU or memory readings after' the onset. The only deployment-adjacent signal is a traffic redistribution: ts-consign-price-service_workload drops from 0.009999 to 0 and its call [ts-consign-price-service -> mysql] has 3 requests before and none after, while several services show roughly doubled workload after the onset (e.g. ts-ui-dashboard 14.41 to 26.06, ts-auth-service 2.956 to 5.383, ts-route-service 4.03 to 6.564, ts-train-service 2.733 to 5.684). That is consistent with a request-mix change rather than a pod restart, since ts-consign-price-service_cpu and _mem remain present and stable (0.002664 to 0.002217; 5.197e+08 to 5.204e+08). The one genuine latency regression is at the caller level: call [ts-user-service -> ts-auth-service] went from 90% within 0.077 s to 0.282 s while ts-auth-service's own latency stayed flat (0.07462 to 0.07402 at p50, 0.07556 to 0.07444 at p90) and ts-user-service's own latency improved (0.002715 to 0.001506), which points at the path between them rather than at a deploy or restart of either service.", "confidence": 0.62}
```

**topology agent** at 03:33:50: 2.78 s, 18052 tokens in (0 cached), 481 out, $0.00300, status 200, stop

```json
{"finding": "The only call-level degradation between services is ts-user-service -> ts-auth-service: 90th-percentile latency rose from 0.077 s before to 0.282 s after (3.7x), while ts-auth-service's own readings stayed normal (latency-90 0.07556 s before vs 0.07444 s after, error 0.0%, CPU 0.7924 -> 0.7327, mem slightly up) and ts-auth-service -> ts-verification-code-service actually got faster (0.00114 -> 0.000943 s). This points to the ts-user-service <-> ts-auth-service edge or ts-user-service's own handling rather than ts-auth-service internals. Supporting this, ts-ui-dashboard -> ts-user-service stayed fast (0.00238 -> 0.00166 s), so ts-user-service's inbound path is fine but its outbound call to ts-auth-service is slow. Also note ts-user-service workload nearly doubled (2.706 -> 5.048) and ts-auth-service workload rose (2.956 -> 5.383), consistent with the incident-time load shift. Separately, several caller->callee edges show 'requests before, none after' (ts-seat-service -> ts-order-other-service 16 before, ts-travel2-service -> ts-seat-service 18 before, ts-preserve-service -> ts-contacts-service 5 before, ts-preserve-service -> ts-user-service 4 before, ts-consign-price-service -> mysql 3 before), but these look like traffic/routing shifts: the corresponding services (ts-order-other-service, ts-seat-service, ts-contacts-service, ts-user-service, ts-consign-price-service) all still have CPU/memory readings after the time and their own latency/error metrics are unchanged or improved, so no service disappeared. The user-visible symptom (ts-ui-dashboard page 2 latency-90 0.0894 -> 0.3 s) is not explained by any ts-ui-dashboard outbound call in the evidence (all ts-ui-dashboard calls are flat or faster), so the slow path is likely behind ts-user-service/ts-auth-service or via a route not instrumented here.", "confidence": 0.55}
```

**monitoring agent** at 03:33:50: 3.14 s, 17101 tokens in (16896 cached), 577 out, $0.00043, status 200, stop

```json
{"finding": "No resource saturation or error-rate anomaly appears in the monitoring data. CPU and memory are stable for mysql and all services (e.g., ts-ui-dashboard CPU 0.01885 -> 0.01793, mem 3.352e+07 -> 3.339e+07; ts-route-service CPU 0.0509 -> 0.04916; ts-order-service CPU 0.03571 -> 0.0213, all post-change CPU values are lower, not higher). Error metrics are 0 before and after for every service reported, including ts-ui-dashboard_error 0 -> 0 and ts-route-service_error 0 -> 0. Workload roughly doubles after 1777653866 for many services (ts-ui-dashboard 14.41 -> 26.06, ts-auth-service 2.956 -> 5.383, ts-train-service 2.733 -> 5.684, ts-route-service 4.03 -> 6.564, ts-user-service 2.706 -> 5.048, ts-basic-service 1.247 -> 2.389), which is a traffic increase rather than a fault signature. Latencies generally improve or stay flat after the time: ts-ui-dashboard latency-90 0.07531 -> 0.07422, ts-travel-plan-service latency-90 0.1037 -> 0.0397, ts-preserve-service latency-90 0.133 -> 0.114, ts-route-plan-service latency-90 0.04965 -> 0.03543, ts-travel-service latency-90 0.02429 -> 0.01768. The only latency worsening is the call [ts-user-service -> ts-auth-service], 90% within 0.077 s before vs 0.282 s after (ts-auth-service's own latency-90 stayed 0.07556 -> 0.07444 and its CPU/mem were stable), which points to a path/caller-side issue between ts-user-service and ts-auth-service rather than to ts-auth-service itself. Also note ts-consign-price-service workload drops from 0.009999 to 0 and its call to mysql has 3 requests before, none after, while its cpu/mem readings continue; several calls (ts-preserve-service -> ts-contacts-service, ts-preserve-service -> ts-user-service, ts-seat-service -> ts-order-other-service, ts-travel2-service -> ts-seat-service) show requests before and none after, and ts-ui-dashboard -> ts-cancel-service shows none before, 2 after. These are traffic-pattern changes, not measured errors or resource pressure.", "confidence": 0.8}
```

**main agent** at 03:33:53: 2.04 s, 2933 tokens in (0 cached), 478 out, $0.00073, status 200, stop

```json
{"title": "Transient network delay on ts-user-service to ts-auth-service path", "summary": "No service failed, crashed, or saturated resources; CPU, memory, and error rates stayed flat or improved everywhere. The only measured degradation was the call from ts-user-service to ts-auth-service, whose 90th-percentile latency rose from 0.077 s to 0.282 s while ts-auth-service's own latency stayed flat at about 0.075 s. This caller-side path delay propagated to ts-ui-dashboard page 2, where 90th-percentile latency rose from 0.0894 s to 0.3 s.", "cause": "The fault is a network_delay on ts-user-service affecting its outbound path to ts-auth-service. Evidence: call [ts-user-service -> ts-auth-service] went from 90% within 0.077 s before to 0.282 s after, while ts-auth-service's own latency-90 stayed 0.07556 s -> 0.07444 s, its error rate was 0.0% before and after, and its CPU/memory were stable (CPU 0.7924 -> 0.7327). ts-user-service's own inbound latency from ts-ui-dashboard stayed fast (0.00238 -> 0.00166 s) and its own latency improved (0.002715 -> 0.001506 s), and ts-auth-service -> ts-verification-code-service got faster (0.00114 -> 0.000943 s). So the delay is specific to the ts-user-service <-> ts-auth-service edge, not to ts-auth-service internals, credentials, or resource pressure. The user-visible symptom matches: ts-ui-dashboard page 2 latency-90 rose from 0.0894 s to 0.3 s, consistent with a request path traversing this delayed edge, while all directly measured ts-ui-dashboard outbound calls were flat or faster.", "root_causes": [{"service": "ts-user-service", "fault_type": "network_delay"}], "propagation": [{"from": "ts-user-service", "to": "ts-auth-service"}, {"from": "ts-auth-service", "to": "ts-ui-dashboard"}]}
```

## Try 2

**security agent** at 03:33:57: 2.28 s, 17095 tokens in (16896 cached), 326 out, $0.00028, status 200, stop

```json
{"finding": "Access-related evidence shows nothing clearly anomalous: authentication and authorization paths stayed healthy (ts-ui-dashboard -> ts-auth-service 0.0% failing before and after, 90% within 0.0757 s before, 0.0746 s after; ts-auth-service -> ts-verification-code-service 0.0% failing, 0.00114 s before, 0.000943 s after; no error-rate increase on ts-auth-service, ts-verification-code-service, or ts-security-service; ts-verification-code-service verifyCode warnings decreased from 1517 to 1251). The only notable access-adjacent change is call [ts-user-service -> ts-auth-service] rising from 0.077 s to 0.282 s at the 90th percentile with 0.0% failures, which may reflect increased credential/auth check load (ts-auth-service workload 2.956 -> 5.383, ts-user-service workload 2.706 -> 5.048) rather than a fault. Logs also show normal credential activity: ts-auth-service checkUserCreateInfo (17 before, 28 after), ts-admin-user-service UPDATE USER and ts-user-service updateUser at 1777653882, and ts-verification-code-service receivedCode/verifyCode entries, with no sign of brute force, privilege escalation, or credential failure. Note the elevated admin-modification activity (route deletes, travel/train/station/order updates) is operational, not an access-control failure.", "confidence": 0.6}
```

**topology agent** at 03:33:57: 2.37 s, 18052 tokens in (17918 cached), 335 out, $0.00027, status 200, stop

```json
{"finding": "Only one call edge shows a clear latency regression: ts-user-service -> ts-auth-service, whose 90th-percentile call time rose from 0.077 s to 0.282 s after 1777653866 (no failures). ts-user-service's own metrics stayed healthy (error 0, latency-90 ~0.0027 s before vs ~0.0015 s after, CPU/mem stable), and ts-auth-service's own readings also stayed normal (ts-auth-service_latency-90 0.0756 s before vs 0.0744 s after, error 0, CPU/mem stable). ts-ui-dashboard's direct calls to ts-auth-service were unchanged (0.0757 s vs 0.0746 s), so the degradation is specific to the ts-user-service -> ts-auth-service path. Everything else on ts-ui-dashboard's fan-out (including ts-preserve-service, ts-travel-plan-service, ts-travel-service, ts-travel2-service, ts-order-service, ts-route-service, ts-food-service, ts-verification-code-service) got faster or stayed flat, and no service errors or disappearances are visible. Note: the user-reported symptom is on ts-ui-dashboard, whose own metrics (latency-90 0.0753 s before vs 0.0742 s after, 0% errors) and all its measured call latencies improved, so the topology evidence does not show a clear cause for the dashboard symptom; the only anomalous edge is ts-user-service -> ts-auth-service.", "confidence": 0.55}
```

**deployments agent** at 03:33:57: 2.54 s, 17101 tokens in (16896 cached), 376 out, $0.00031, status 200, stop

```json
{"finding": "No deployment-level anomaly is visible: every service in the list still reports CPU and memory readings in the 5min after 1777653866, so nothing disappeared or was down, and no restarts or readiness gaps are shown. Workload roughly doubled across most services after 1777653866 (e.g. ts-ui-dashboard 14.41 -> 26.06, ts-auth-service 2.956 -> 5.383, ts-train-service 2.733 -> 5.684, ts-user-service 2.706 -> 5.048, ts-route-service 4.03 -> 6.564) with error rates still 0 in all services, consistent with the traffic shift rather than a rollout. A few services show zero workload after the time (ts-consign-price-service 0.009999 -> 0, and calls ts-consign-price-service -> mysql 3 before, none after; also ts-preserve-service -> ts-contacts-service/ts-user-service, ts-seat-service -> ts-order-other-service, ts-travel2-service -> ts-seat-service went to zero requests), which is a drop in callers' traffic rather than a missing service, since those targets keep reporting CPU/memory and their own other callers stay normal. The only call-level latency regression is ts-user-service -> ts-auth-service (90% within 0.077 s before, 0.282 s after) while ts-auth-service's own latency stayed flat (latency-90 0.07556 -> 0.07444) and its cpu/mem are normal, pointing at the ts-user-service side or the path between them, not at ts-auth-service deployment state. No service shows restart- or deployment-related evidence.", "confidence": 0.8}
```

**monitoring agent** at 03:33:57: 2.64 s, 17101 tokens in (16896 cached), 470 out, $0.00036, status 200, stop

```json
{"finding": "Infrastructure metrics are essentially flat across the incident boundary: mysql CPU 0.02225 -> 0.02335 and memory 3.888e+08 -> 3.89e+08, all service CPU and memory readings remain present and normal (no service disappears or restarts), and no error metrics rise (ts-ui-dashboard_error, ts-route-service_error, ts-order-service_error etc. all 0 before and after). The only signal is a load increase after 1777653866: ts-ui-dashboard_workload 14.41 -> 26.06, ts-auth-service 2.956 -> 5.383, ts-route-service 4.03 -> 6.564, ts-train-service 2.733 -> 5.684, ts-basic-service 1.247 -> 2.389, ts-admin-travel-service 0.13 -> 0.3245, ts-admin-route-service 0.09332 -> 0.2074, ts-admin-user-service 0.27 -> 0.5486, while latencies mostly decreased (e.g. ts-ui-dashboard_latency-90 0.07531 -> 0.07422, ts-travel-plan-service_latency-90 0.1037 -> 0.0397). One outlier: call [ts-user-service -> ts-auth-service] 90th percentile 0.077 s before -> 0.282 s after with 0.0% failing, while ts-auth-service's own latency-90 stayed at 0.07444 s and its CPU/memory were normal, suggesting the slowdown is in ts-user-service's side of that call or the path between them rather than in ts-auth-service. A few call pairs drop to zero after (ts-consign-price-service -> mysql, ts-preserve-service -> ts-contacts-service, ts-preserve-service -> ts-user-service, ts-seat-service -> ts-order-other-service, ts-travel2-service -> ts-seat-service), which is consistent with traffic shifting away from those flows rather than a resource failure. No CPU, memory or error anomaly supports a resource-exhaustion or crash root cause.", "confidence": 0.7}
```

**logs agent** at 03:33:57: 5.12 s, 17100 tokens in (16896 cached), 531 out, $0.00040, status 200, stop

```json
{"finding": "Logs show no service outage, restart, or resource exhaustion: every service retains CPU/memory readings after 1777653866, and error metrics are 0 both before and after. The dominant log pattern is a pre-existing, worsening 'Route not found' / 'No content with the routeId' condition in ts-route-service and its callers: ts-route-service 'Find route error][Route not found' rose from 186 to 265 (single RouteId) and 110 to 197 (RouteIds list), ts-basic-service 'Get Route By Ids Failed' 113 to 207, ts-travel2-service 'Get Route By Id Fail][Route not found' 61 to 131, ts-travel-service 'No content with the routeId' 115 to 125, ts-admin-travel-service 'Get Route By Id Failed' 5 to 15. Workload roughly doubled across almost all services after the start time (e.g. ts-ui-dashboard 14.41 to 26.06, ts-route-service 4.03 to 6.564, ts-train-service 2.733 to 5.684), while latencies mostly improved (ts-ui-dashboard latency-90 0.07531 to 0.07422, ts-route-service latency-90 0.008406 to 0.009192), and no call shows any failing percentage. The only latency regression in the call data is ts-user-service -> ts-auth-service, 90th percentile 0.077 s before vs 0.282 s after, with ts-auth-service's own latency unchanged (latency-90 0.07556 to 0.07444) and its workload rising 2.956 to 5.383. Several calls stop after the start time (ts-preserve-service -> ts-contacts-service, -> ts-user-service; ts-seat-service -> ts-order-other-service; ts-travel2-service -> ts-seat-service; ts-consign-price-service -> mysql), and ts-consign-price-service_workload drops to 0, though its CPU/memory readings continue. Logs therefore show a traffic increase plus persistent route-lookup misses and one slow user-service->auth-service edge, but no clear log-level evidence of the reported ts-ui-dashboard latency degradation (0.0894 s to 0.3 s on page 2 is not corroborated by ts-ui-dashboard_latency-90, which decreased).", "confidence": 0.62}
```

**main agent** at 03:34:03: 1.75 s, 2950 tokens in (384 cached), 347 out, $0.00059, status 200, stop

```json
{
  "title": "ts-auth-service request delay on the ts-user-service path",
  "summary": "ts-user-service calls to ts-auth-service became slow after 1777653866, with the 90th-percentile call time rising from 0.077 s to 0.282 s while ts-auth-service's own latency, CPU and memory stayed normal. The delay affected the authentication leg of user-profile requests, so user-facing ts-ui-dashboard requests depending on that path were slow or failed, while unrelated traffic remained healthy.",
  "cause": "ts-auth-service (or the path to it) delayed requests specifically from ts-user-service: call [ts-user-service -> ts-auth-service] rose from 0.077 s to 0.282 s at the 90th percentile with 0.0% failing, while ts-auth-service_latency-90 stayed at 0.07444 s and its CPU/memory were normal. This points to request_delay at ts-auth-service rather than a resource or code fault; the only other signal was a general workload increase (ts-ui-dashboard 14.41 -> 26.06, ts-auth-service 2.956 -> 5.383), which does not explain the isolated edge slowdown.",
  "root_causes": [
    {
      "service": "ts-auth-service",
      "fault_type": "request_delay"
    }
  ],
  "propagation": [
    {
      "from": "ts-auth-service",
      "to": "ts-user-service"
    },
    {
      "from": "ts-user-service",
      "to": "ts-ui-dashboard"
    }
  ]
}
```

## Try 3

**logs agent** at 03:34:06: 2.33 s, 17100 tokens in (16896 cached), 289 out, $0.00025, status 200, stop

```json
{"finding": "Logs show no clear fault signature in any service: error/warn rates are steady or decrease across the window (e.g. ts-verification-code-service WARN 'Cookie not found' 1517 before vs 1251 after; ts-route-service ERROR 'Route not found' 186 before vs 265 after, in line with a workload rise from 4.03 to 6.564). Business errors such as 'Order already exists' (ts-order-service 3->4), 'Train already exists' (ts-train-service 4->6) and 'Station Already exists' (ts-station-service 3->7) are routine and small. No log line indicates a crash, restart, timeout, or failure spike at or after 1777653866. The only anomaly visible in the logs is the sharp drop in 'Seat][Left ticket info is empty' on ts-order-service (49 before -> 5 after) and the shift in ts-seat-service 'Order is Null.' (38 before -> 7 after), consistent with ts-seat-service's calls to ts-order-other-service stopping (16 requests before, none after) and ts-travel2-service -> ts-seat-service stopping (18 before, none after), but these are traffic-shape changes, not errors. No log evidence of a cause here.", "confidence": 0.55}
```

**deployments agent** at 03:34:06: 2.41 s, 17101 tokens in (16896 cached), 295 out, $0.00026, status 200, stop

```json
{"finding": "Deployments view: no service shows a restart, readiness change, or missing CPU/memory readings around 1777653866 — every service in the list (including ts-ui-dashboard, ts-consign-price-service, and all ts-* and ts2) still reports cpu and mem in the 5min after, and all latency/error metrics are unchanged or improved (e.g. ts-ui-dashboard_latency-90 0.07531 -> 0.07422, errors 0 -> 0). The only notable shift is in call volume: several caller->callee pairs stopped sending traffic after the incident — call [ts-consign-price-service -> mysql] 3 requests before, none after; call [ts-preserve-service -> ts-contacts-service] 5 before, none after; call [ts-preserve-service -> ts-user-service] 4 before, none after; call [ts-seat-service -> ts-order-other-service] 16 before, none after; call [ts-travel2-service -> ts-seat-service] 18 before, none after — while ts-consign-price-service_workload dropped to 0 in the 5min after. These look like traffic-path/usage changes rather than a deployment or pod lifecycle event, since the services themselves remained up. No deployment-level evidence of a fault in my area.", "confidence": 0.55}
```

**topology agent** at 03:34:06: 2.66 s, 18052 tokens in (17918 cached), 334 out, $0.00027, status 200, stop

```json
{"finding": "The only call that degraded markedly is ts-user-service -> ts-auth-service: 90th-percentile latency rose from 0.077 s before to 0.282 s after, while ts-auth-service's own metrics stayed normal (latency-90 0.07556 -> 0.07444 s, error 0, workload 2.956 -> 5.383, CPU 0.79 -> 0.73). That points to the delay being on the ts-user-service side of the link or in transit, not inside ts-auth-service. Supporting context: ts-admin-user-service -> ts-user-service (0.0834 -> 0.0839 s) and ts-ui-dashboard -> ts-user-service (0.00238 -> 0.00166 s) both stayed flat, so the degradation is isolated to the user-service-to-auth-service edge; ts-user-service's own workload roughly doubled (2.706 -> 5.048) and ts-auth-service's workload also rose (2.956 -> 5.383), so the increased load could expose a serialization/contention issue at ts-user-service rather than a fault in ts-auth-service. All other call edges in the evidence are unchanged or improved, and no service shows errors or missing CPU/memory readings. The ts-ui-dashboard symptom of higher latency (page 2 90th percentile 0.0894 -> 0.3 s) is not explained by any single downstream edge except this ts-user-service -> ts-auth-service link, so that edge is the primary suspect.", "confidence": 0.55}
```

**security agent** at 03:34:06: 2.8 s, 17095 tokens in (16896 cached), 425 out, $0.00034, status 200, stop

```json
{"finding": "In the access-control area the only notable signal is a latency change on calls from ts-user-service to ts-auth-service: 90% finished within 0.077 s before, 0.282 s after (about 3.7x slower), with 0.0% failing before and after. ts-auth-service itself stayed healthy: its own workload rose from mean 2.956 to 5.383 and its latency-50/90 were essentially unchanged (0.07462/0.07556 s before vs 0.07402/0.07444 s after), and ts-user-service's own latency-90 improved (0.002715 s before vs 0.001506 s after). This pattern points to delay introduced at the caller ts-user-service or on the path to ts-auth-service, not inside ts-auth-service. Related authentication activity also increased after the incident time: ts-auth-service checkUserCreateInfo log lines 17 before to 28 after, ts-verification-code-service workload 6.706 to 11.07 with 1517 to 1251 'Cookie not found' / 'Code not found' warnings (a drop, consistent with fewer verification failures), and ts-ui-dashboard -> ts-auth-service calls stayed at 0.0% failing with latency-90 0.0757 s before vs 0.0746 s after. There is no evidence of authentication failures, rejected credentials, permission errors, or credential misuse: error metrics are 0 for ts-auth-service, ts-user-service, ts-verification-code-service and ts-admin-user-service before and after. Note that ts-admin-user-service (workload 0.27 to 0.5486) and ts-user-service (workload 2.706 to 5.048) saw roughly doubled traffic alongside a user-update log (ts-admin-user-service UPDATE USER and ts-user-service updateUser at 1777653882), which is consistent with a broad load increase rather than an access-control fault.", "confidence": 0.55}
```

**monitoring agent** at 03:34:06: 4.07 s, 17101 tokens in (16896 cached), 421 out, $0.00033, status 200, stop

```json
{"finding": "No monitoring anomaly explains the ts-ui-dashboard symptom. All service metrics are flat or improved after 1777653866: ts-ui-dashboard_error stays 0, latency-90 is 0.07531 s before vs 0.07422 s after, latency-50 0.003632 s vs 0.002917 s, and workload rises from 14.41 to 26.06 with no error increase. Every backend call from ts-ui-dashboard has 0.0% failing before and after, with equal or lower latency (e.g. ts-ui-dashboard -> ts-preserve-service 0.122 s before vs 0.0923 s after; -> ts-travel-plan-service 0.107 s vs 0.0396 s). No service shows CPU or memory exhaustion, restart, or disappearance; mysql stays at 0.02225/0.02335 CPU and 3.888e+08/3.89e+08 mem. The only notable degradation is call [ts-user-service -> ts-auth-service], 90% within 0.077 s before vs 0.282 s after (0.0% failing), but ts-auth-service's own latency is unchanged (latency-90 0.07556 s vs 0.07444 s) and ts-ui-dashboard -> ts-auth-service is unchanged (0.0757 s vs 0.0746 s), so this is an isolated caller-side effect and does not account for the dashboard symptom. A few low-volume call paths drop to zero after the incident time (ts-consign-price-service -> mysql, ts-preserve-service -> ts-contacts-service and -> ts-user-service, ts-seat-service -> ts-order-other-service, ts-travel2-service -> ts-seat-service, ts-ui-dashboard page 1 requests), which reflects reduced traffic on those paths rather than resource or error signals. Monitoring shows no fault in resource, error, or latency metrics.", "confidence": 0.7}
```

**main agent** at 03:34:10: 2.32 s, 2678 tokens in (384 cached), 450 out, $0.00062, status 200, stop

```json
{"title": "Isolated latency on ts-user-service -> ts-auth-service edge, no clear root cause", "summary": "Users reported slow or failing requests on ts-ui-dashboard starting at 1777653866. Monitoring, logs, deployments and topology all show no service outage, resource exhaustion, error spike, or restart; every backend edge is flat or improved except ts-user-service -> ts-auth-service, whose 90th-percentile latency rose from 0.077 s to 0.282 s while ts-auth-service itself stayed healthy. The dashboard symptom therefore cannot be tied to a confirmed fault in any single service.", "cause": "The only degraded signal is the call [ts-user-service -> ts-auth-service]: 90% within 0.077 s before vs 0.282 s after (0.0% failing). ts-auth-service's own readings are unchanged (latency-90 0.07556 s vs 0.07444 s, error 0, CPU 0.79 vs 0.73, workload 2.956 vs 5.383), and ts-user-service's own latency-90 improved (0.002715 s vs 0.001506 s), so the delay sits at the caller side of that edge or in transit, not inside ts-auth-service. Other callers of ts-auth-service (ts-ui-dashboard -> ts-auth-service, 0.0757 s vs 0.0746 s) are unaffected, and ts-user-service workload roughly doubled (2.706 vs 5.048), suggesting contention at ts-user-service under the load rise. However, ts-user-service's own latency improved and no errors appeared, and ts-ui-dashboard latency-90 is actually lower after (0.07531 s vs 0.07422 s) with 0 errors, so the reported dashboard symptom is not explained; evidence is weak (all specialists 0.55-0.7).", "root_causes": [{"service": "ts-user-service", "fault_type": "request_delay"}], "propagation": [{"from": "ts-user-service", "to": "ts-auth-service"}]}
```

## Claims of the first try

| Verdict | Claim | Why |
|---|---|---|
| not_enough_evidence | The incident was a transient network delay on the ts-user-service to ts-auth-service path | it makes no statement the records cover |
| not_enough_evidence | No service failed, crashed, or saturated resources | it makes no statement the records cover |
| not_enough_evidence | CPU, memory, and error rates stayed flat or improved everywhere | it is about something the records do not cover |
| not_enough_evidence | The only measured degradation was the call from ts-user-service to ts-auth-service | ts-user-service -> ts-auth-service: it states no change or value to check |
| not_enough_evidence | The 90th-percentile latency of the ts-user-service to ts-auth-service call rose from 0.077 s to 0.282 s | ts-auth-service latency-50 went from 0.07462 to 0.07402: the direction is opposite, the values differ; not checked: 90th-percentile call |
| not_enough_evidence | ts-auth-service's own latency stayed flat at about 0.075 s | ts-auth-service latency-50 went from 0.07462 to 0.07402; not checked: s stayed |
| not_enough_evidence | The caller-side path delay propagated to ts-ui-dashboard page 2 | it makes no statement the records cover |
| not_enough_evidence | ts-ui-dashboard page 2 90th-percentile latency rose from 0.0894 s to 0.3 s | ts-ui-dashboard latency-50 went from 0.003632 to 0.002917: the direction is opposite, the values differ; not checked: page 2 90th-percentile |
| not_enough_evidence | The fault is a network_delay on ts-user-service affecting its outbound path to ts-auth-service | it makes no statement the records cover |
| not_enough_evidence | The ts-user-service to ts-auth-service call went from 90% within 0.077 s before to 0.282 s after | it is unclear what it says about the call |
| not_enough_evidence | ts-auth-service's own latency-90 stayed 0.07556 s -> 0.07444 s | ts-auth-service latency-90 went from 0.07556 to 0.07444; not checked: s stayed |
| not_enough_evidence | ts-auth-service's error rate was 0.0% before and after | ts-auth-service error went from 0 to 0; not checked: s |
| not_enough_evidence | ts-auth-service's CPU and memory were stable, with CPU 0.7924 -> 0.7327 | ts-auth-service cpu went from 0.7924 to 0.7327; ts-auth-service mem went from 5.874e+08 to 6.049e+08; not checked: s |
| not_enough_evidence | ts-user-service's own inbound latency from ts-ui-dashboard stayed fast (0.00238 -> 0.00166 s) | ts-ui-dashboard latency-50 went from 0.003632 to 0.002917: the values differ; not checked: s inbound stayed fast |
| not_enough_evidence | ts-user-service's own latency improved (0.002715 -> 0.001506 s) | ts-user-service latency-90 went from 0.002715 to 0.001506; not checked: s |
| not_enough_evidence | ts-auth-service to ts-verification-code-service got faster (0.00114 -> 0.000943 s) | it makes no statement the records cover |
| not_enough_evidence | The delay is specific to the ts-user-service <-> ts-auth-service edge | it makes no statement the records cover |
| not_enough_evidence | The delay is not due to ts-auth-service internals, credentials, or resource pressure | it makes no statement the records cover |
| not_enough_evidence | The user-visible symptom matches: ts-ui-dashboard page 2 latency-90 rose from 0.0894 s to 0.3 s | ts-ui-dashboard latency-90 went from 0.07531 to 0.07422: the direction is opposite, the values differ; not checked: user-visible symptom matches page 2 |
| not_enough_evidence | The ts-ui-dashboard page 2 latency increase is consistent with a request path traversing the delayed edge | ts-ui-dashboard latency-50 went from 0.003632 to 0.002917: the direction is opposite, the value differs; not checked: page consistent request path traversing delayed |
| not_enough_evidence | All directly measured ts-ui-dashboard outbound calls were flat or faster | it makes no statement the records cover |
