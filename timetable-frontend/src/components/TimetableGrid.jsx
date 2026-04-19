const days = ["Time","Mon","Tue","Wed","Thu","Fri","Sat","Sun"];

const times = [
  "09:00 - 10:00",
  "10:00 - 11:00",
  "11:00 - 12:00",
  "14:00 - 15:00",
  "15:00 - 16:00"
];

function TimetableGrid() {
  return (
    <div className="overflow-auto">
      <table className="w-full border">
        <thead>
          <tr>
            {days.map((d) => (
              <th key={d} className="border p-3 bg-gray-200">{d}</th>
            ))}
          </tr>
        </thead>

        <tbody>
          {times.map((t) => (
            <tr key={t}>
              <td className="border p-3 font-medium">{t}</td>

              {days.slice(1).map((day) => (
                <td key={day} className="border p-3 text-center text-gray-400">
                  Click to add
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default TimetableGrid;
