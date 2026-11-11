//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Horoscope {
  /// Returns a new [Horoscope] instance.
  Horoscope({
    required this.kind,
    required this.period,
    required this.start,
    required this.end,
    required this.language,
    required this.moonSign,
    required this.moonSignKey,
    required this.moonSignName,
    required this.overallScore,
    required this.overallBand,
    this.areas = const [],
    required this.summary,
    this.textSource,
    this.keyDates = const [],
    this.events = const [],
    required this.lucky,
    this.dos = const [],
    this.donts = const [],
    this.remedies = const [],
    required this.remediesDisclaimer,
    this.predictions = const [],
    this.dasha = const [],
    this.varshphal,
    required this.versions,
    required this.disclaimer,
  });

  HoroscopeKindEnum kind;

  HoroscopePeriodEnum period;

  DateTime start;

  DateTime end;

  String language;

  /// Minimum value: 1
  /// Maximum value: 12
  int moonSign;

  String moonSignKey;

  String moonSignName;

  /// Minimum value: 0
  /// Maximum value: 100
  int overallScore;

  String overallBand;

  List<AreaOut> areas;

  String summary;

  HoroscopeTextSourceEnum? textSource;

  List<KeyDateOut> keyDates;

  List<EventOut> events;

  LuckyOut lucky;

  List<String> dos;

  List<String> donts;

  List<RemedyOut> remedies;

  String remediesDisclaimer;

  List<PredictionOut> predictions;

  List<DashaOut> dasha;

  VarshphalOut? varshphal;

  HoroscopeModelsVersions versions;

  String disclaimer;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Horoscope &&
    other.kind == kind &&
    other.period == period &&
    other.start == start &&
    other.end == end &&
    other.language == language &&
    other.moonSign == moonSign &&
    other.moonSignKey == moonSignKey &&
    other.moonSignName == moonSignName &&
    other.overallScore == overallScore &&
    other.overallBand == overallBand &&
    _deepEquality.equals(other.areas, areas) &&
    other.summary == summary &&
    other.textSource == textSource &&
    _deepEquality.equals(other.keyDates, keyDates) &&
    _deepEquality.equals(other.events, events) &&
    other.lucky == lucky &&
    _deepEquality.equals(other.dos, dos) &&
    _deepEquality.equals(other.donts, donts) &&
    _deepEquality.equals(other.remedies, remedies) &&
    other.remediesDisclaimer == remediesDisclaimer &&
    _deepEquality.equals(other.predictions, predictions) &&
    _deepEquality.equals(other.dasha, dasha) &&
    other.varshphal == varshphal &&
    other.versions == versions &&
    other.disclaimer == disclaimer;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (kind.hashCode) +
    (period.hashCode) +
    (start.hashCode) +
    (end.hashCode) +
    (language.hashCode) +
    (moonSign.hashCode) +
    (moonSignKey.hashCode) +
    (moonSignName.hashCode) +
    (overallScore.hashCode) +
    (overallBand.hashCode) +
    (areas.hashCode) +
    (summary.hashCode) +
    (textSource == null ? 0 : textSource!.hashCode) +
    (keyDates.hashCode) +
    (events.hashCode) +
    (lucky.hashCode) +
    (dos.hashCode) +
    (donts.hashCode) +
    (remedies.hashCode) +
    (remediesDisclaimer.hashCode) +
    (predictions.hashCode) +
    (dasha.hashCode) +
    (varshphal == null ? 0 : varshphal!.hashCode) +
    (versions.hashCode) +
    (disclaimer.hashCode);

  @override
  String toString() => 'Horoscope[kind=$kind, period=$period, start=$start, end=$end, language=$language, moonSign=$moonSign, moonSignKey=$moonSignKey, moonSignName=$moonSignName, overallScore=$overallScore, overallBand=$overallBand, areas=$areas, summary=$summary, textSource=$textSource, keyDates=$keyDates, events=$events, lucky=$lucky, dos=$dos, donts=$donts, remedies=$remedies, remediesDisclaimer=$remediesDisclaimer, predictions=$predictions, dasha=$dasha, varshphal=$varshphal, versions=$versions, disclaimer=$disclaimer]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'kind'] = this.kind;
      json[r'period'] = this.period;
      json[r'start'] = _dateFormatter.format(this.start.toUtc());
      json[r'end'] = _dateFormatter.format(this.end.toUtc());
      json[r'language'] = this.language;
      json[r'moon_sign'] = this.moonSign;
      json[r'moon_sign_key'] = this.moonSignKey;
      json[r'moon_sign_name'] = this.moonSignName;
      json[r'overall_score'] = this.overallScore;
      json[r'overall_band'] = this.overallBand;
      json[r'areas'] = this.areas;
      json[r'summary'] = this.summary;
    if (this.textSource != null) {
      json[r'text_source'] = this.textSource;
    } else {
      json[r'text_source'] = null;
    }
      json[r'key_dates'] = this.keyDates;
      json[r'events'] = this.events;
      json[r'lucky'] = this.lucky;
      json[r'dos'] = this.dos;
      json[r'donts'] = this.donts;
      json[r'remedies'] = this.remedies;
      json[r'remedies_disclaimer'] = this.remediesDisclaimer;
      json[r'predictions'] = this.predictions;
      json[r'dasha'] = this.dasha;
    if (this.varshphal != null) {
      json[r'varshphal'] = this.varshphal;
    } else {
      json[r'varshphal'] = null;
    }
      json[r'versions'] = this.versions;
      json[r'disclaimer'] = this.disclaimer;
    return json;
  }

  /// Returns a new [Horoscope] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Horoscope? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Horoscope[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Horoscope[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Horoscope(
        kind: HoroscopeKindEnum.fromJson(json[r'kind'])!,
        period: HoroscopePeriodEnum.fromJson(json[r'period'])!,
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r'')!,
        language: mapValueOfType<String>(json, r'language')!,
        moonSign: mapValueOfType<int>(json, r'moon_sign')!,
        moonSignKey: mapValueOfType<String>(json, r'moon_sign_key')!,
        moonSignName: mapValueOfType<String>(json, r'moon_sign_name')!,
        overallScore: mapValueOfType<int>(json, r'overall_score')!,
        overallBand: mapValueOfType<String>(json, r'overall_band')!,
        areas: AreaOut.listFromJson(json[r'areas']),
        summary: mapValueOfType<String>(json, r'summary')!,
        textSource: HoroscopeTextSourceEnum.fromJson(json[r'text_source']),
        keyDates: KeyDateOut.listFromJson(json[r'key_dates']),
        events: EventOut.listFromJson(json[r'events']),
        lucky: LuckyOut.fromJson(json[r'lucky'])!,
        dos: json[r'dos'] is Iterable
            ? (json[r'dos'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        donts: json[r'donts'] is Iterable
            ? (json[r'donts'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        remedies: RemedyOut.listFromJson(json[r'remedies']),
        remediesDisclaimer: mapValueOfType<String>(json, r'remedies_disclaimer')!,
        predictions: PredictionOut.listFromJson(json[r'predictions']),
        dasha: DashaOut.listFromJson(json[r'dasha']),
        varshphal: VarshphalOut.fromJson(json[r'varshphal']),
        versions: HoroscopeModelsVersions.fromJson(json[r'versions'])!,
        disclaimer: mapValueOfType<String>(json, r'disclaimer')!,
      );
    }
    return null;
  }

  static List<Horoscope> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Horoscope>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Horoscope.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Horoscope> mapFromJson(dynamic json) {
    final map = <String, Horoscope>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Horoscope.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Horoscope-objects as value to a dart map
  static Map<String, List<Horoscope>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Horoscope>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Horoscope.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'kind',
    'period',
    'start',
    'end',
    'language',
    'moon_sign',
    'moon_sign_key',
    'moon_sign_name',
    'overall_score',
    'overall_band',
    'areas',
    'summary',
    'key_dates',
    'events',
    'lucky',
    'dos',
    'donts',
    'remedies',
    'remedies_disclaimer',
    'predictions',
    'versions',
    'disclaimer',
  };
}


class HoroscopeKindEnum {
  /// Instantiate a new enum with the provided [value].
  const HoroscopeKindEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const generic = HoroscopeKindEnum._(r'generic');
  static const personal = HoroscopeKindEnum._(r'personal');

  /// List of all possible values in this [enum][HoroscopeKindEnum].
  static const values = <HoroscopeKindEnum>[
    generic,
    personal,
  ];

  static HoroscopeKindEnum? fromJson(dynamic value) => HoroscopeKindEnumTypeTransformer().decode(value);

  static List<HoroscopeKindEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <HoroscopeKindEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = HoroscopeKindEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [HoroscopeKindEnum] to String,
/// and [decode] dynamic data back to [HoroscopeKindEnum].
class HoroscopeKindEnumTypeTransformer {
  factory HoroscopeKindEnumTypeTransformer() => _instance ??= const HoroscopeKindEnumTypeTransformer._();

  const HoroscopeKindEnumTypeTransformer._();

  String encode(HoroscopeKindEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a HoroscopeKindEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  HoroscopeKindEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'generic': return HoroscopeKindEnum.generic;
        case r'personal': return HoroscopeKindEnum.personal;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [HoroscopeKindEnumTypeTransformer] instance.
  static HoroscopeKindEnumTypeTransformer? _instance;
}



class HoroscopePeriodEnum {
  /// Instantiate a new enum with the provided [value].
  const HoroscopePeriodEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const daily = HoroscopePeriodEnum._(r'daily');
  static const weekly = HoroscopePeriodEnum._(r'weekly');
  static const monthly = HoroscopePeriodEnum._(r'monthly');
  static const quarterly = HoroscopePeriodEnum._(r'quarterly');
  static const yearly = HoroscopePeriodEnum._(r'yearly');

  /// List of all possible values in this [enum][HoroscopePeriodEnum].
  static const values = <HoroscopePeriodEnum>[
    daily,
    weekly,
    monthly,
    quarterly,
    yearly,
  ];

  static HoroscopePeriodEnum? fromJson(dynamic value) => HoroscopePeriodEnumTypeTransformer().decode(value);

  static List<HoroscopePeriodEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <HoroscopePeriodEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = HoroscopePeriodEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [HoroscopePeriodEnum] to String,
/// and [decode] dynamic data back to [HoroscopePeriodEnum].
class HoroscopePeriodEnumTypeTransformer {
  factory HoroscopePeriodEnumTypeTransformer() => _instance ??= const HoroscopePeriodEnumTypeTransformer._();

  const HoroscopePeriodEnumTypeTransformer._();

  String encode(HoroscopePeriodEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a HoroscopePeriodEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  HoroscopePeriodEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'daily': return HoroscopePeriodEnum.daily;
        case r'weekly': return HoroscopePeriodEnum.weekly;
        case r'monthly': return HoroscopePeriodEnum.monthly;
        case r'quarterly': return HoroscopePeriodEnum.quarterly;
        case r'yearly': return HoroscopePeriodEnum.yearly;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [HoroscopePeriodEnumTypeTransformer] instance.
  static HoroscopePeriodEnumTypeTransformer? _instance;
}



class HoroscopeTextSourceEnum {
  /// Instantiate a new enum with the provided [value].
  const HoroscopeTextSourceEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const template = HoroscopeTextSourceEnum._(r'template');
  static const llm = HoroscopeTextSourceEnum._(r'llm');

  /// List of all possible values in this [enum][HoroscopeTextSourceEnum].
  static const values = <HoroscopeTextSourceEnum>[
    template,
    llm,
  ];

  static HoroscopeTextSourceEnum? fromJson(dynamic value) => HoroscopeTextSourceEnumTypeTransformer().decode(value);

  static List<HoroscopeTextSourceEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <HoroscopeTextSourceEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = HoroscopeTextSourceEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [HoroscopeTextSourceEnum] to String,
/// and [decode] dynamic data back to [HoroscopeTextSourceEnum].
class HoroscopeTextSourceEnumTypeTransformer {
  factory HoroscopeTextSourceEnumTypeTransformer() => _instance ??= const HoroscopeTextSourceEnumTypeTransformer._();

  const HoroscopeTextSourceEnumTypeTransformer._();

  String encode(HoroscopeTextSourceEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a HoroscopeTextSourceEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  HoroscopeTextSourceEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'template': return HoroscopeTextSourceEnum.template;
        case r'llm': return HoroscopeTextSourceEnum.llm;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [HoroscopeTextSourceEnumTypeTransformer] instance.
  static HoroscopeTextSourceEnumTypeTransformer? _instance;
}


