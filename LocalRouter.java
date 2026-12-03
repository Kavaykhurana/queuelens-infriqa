import java.util.*;
import java.util.regex.Pattern;

/** Small multinomial Naive Bayes model trained at startup on synthetic examples. */
final class LocalRouter {
  private static final Pattern SEP = Pattern.compile("[^a-z0-9]+");
  private static final Set<String> STOP=Set.of("the","a","an","is","to","i","my","on","and","at","our","for","with","after","can","not","in","it","when","of");
  private static final Map<QueueLens.Route,List<String>> EXAMPLES=Map.of(
    QueueLens.Route.ACCESS,List.of("forgot password reset credentials","account locked login refused","mfa authenticator code rejected","sign in denied portal","unable authenticate username","single sign on identity access","incorrect password login","account security recovery"),
    QueueLens.Route.CONNECTIVITY,List.of("wifi wireless disconnect internet","ethernet network cable unplugged","cannot connect to vpn","access point connection slow","internet network timeout","hotspot packet loss network","wireless drops signal library","vpn tunnel handshake connection"),
    QueueLens.Route.DEVICES,List.of("printer toner paper jam","projector no picture display","broken laptop battery charger","keyboard keys stopped working","monitor display black screen","mouse trackpad pointer frozen","printer queue ink cartridge","computer speakers microphone headset"),
    QueueLens.Route.GENERAL,List.of("need help unclear question","follow up previous request","what happened yesterday","please contact person advisor","where can someone help","question about service process","how do i request support","not sure what changed"));
  private final Map<QueueLens.Route,Map<String,Integer>> counts=new EnumMap<>(QueueLens.Route.class);
  private final Map<QueueLens.Route,Integer> totals=new EnumMap<>(QueueLens.Route.class);
  private final Set<String> vocabulary=new HashSet<>();
  LocalRouter(){EXAMPLES.forEach((route,examples)->{
    Map<String,Integer> terms=new HashMap<>();int n=0;
    for(String example:examples)for(String token:tokens(example)){terms.merge(token,1,Integer::sum);vocabulary.add(token);n++;}
    counts.put(route,terms);totals.put(route,n);
  });}
  private static List<String> tokens(String v){
    return Arrays.stream(SEP.split(v.toLowerCase(Locale.ROOT).replace("wi-fi","wifi"))).filter(t->t.length()>1&&!STOP.contains(t)).toList();
  }
  QueueLens.Route route(String text){
    List<String> signals=tokens(text).stream().filter(vocabulary::contains).distinct().toList();
    if(signals.size()<2)return null;
    QueueLens.Route best=null; double highest=Double.NEGATIVE_INFINITY,second=highest;
    for(var c:QueueLens.Route.values()){
      double score=0;
      for(var token:signals)score+=Math.log((counts.get(c).getOrDefault(token,0)+1.0)/(totals.get(c)+vocabulary.size()));
      if(score>highest){second=highest;highest=score;best=c;}else if(score>second)second=score;
    }
    return highest-second>=0.9?best:null;
  }
}
