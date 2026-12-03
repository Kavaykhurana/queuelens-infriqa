public class QueueLensTest {
  public static void main(String[] args) {
    assert QueueLens.classify("My Wi-Fi doesn't work",null).route()==QueueLens.Route.CONNECTIVITY;
    assert QueueLens.classify("I lost access to MFA",null).route()==QueueLens.Route.ACCESS;
    assert QueueLens.classify("A broken projector",null).route()==QueueLens.Route.DEVICES;
    assert QueueLens.classify("Hello",null).route()==QueueLens.Route.GENERAL;
    assert QueueLens.classify("Hello",s->QueueLens.Route.ACCESS).mode().equals("MODEL");
    assert QueueLens.classify("Wi-Fi",s->{throw new java.io.IOException();}).mode().equals("RULES");
    assert QueueLens.json("a\nb").contains("\\u000a");
    for(int i=0;i<6;i++) assert QueueLens.permitModel(42);
    assert !QueueLens.permitModel(42);
    assert QueueLens.permitModel(43);
    System.out.println("15 assertions passed");
  }
}
